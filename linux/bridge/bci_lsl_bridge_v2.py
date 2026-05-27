#!/usr/bin/env python3
"""BCIduino EEG to LSL bridge (v2).

Reads 6-channel 24-bit EEG data from BCIduino via USB dongle at 460800 baud.
Publishes as an LSL stream for downstream consumers (e.g., ssvep_car.py).

Packet format (24 bytes):
  [0x03] [0x18] [Ch1_H Ch1_M Ch1_L] ... [Ch6_H Ch6_M Ch6_L] [counter] [status] [0xAB] [0x55]
"""

import os
import sys
import time
import signal
import serial

BAUD_RATE = 460800
NUM_CHANNELS = 6
PACKET_SIZE = 24
SYNC_BYTES = bytes([0xAB, 0x55])
LENGTH_BYTE = 0x18
PAYLOAD_SIZE = 22  # bytes between sync markers
SCALE_FACTOR = 4.5 / (2**23 * 24)  # ADS1299: Vref=4.5V, gain=24


def find_port():
    port = os.environ.get("BCIDUINO_PORT")
    if port:
        return port
    candidates = ["/dev/ttyUSB0", "/dev/ttyUSB1"]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise OSError("No BCIduino port found. Set BCIDUINO_PORT env var.")


def parse_packet(pkt: bytes):
    """Parse 22-byte payload into 6 channels of signed 24-bit values (in µV).

    Payload: [type] [0x18] [Ch1..Ch6 × 3 bytes] [counter] [status]
    """
    channels = []
    for ch in range(NUM_CHANNELS):
        offset = 2 + ch * 3
        val = (pkt[offset] << 16) | (pkt[offset + 1] << 8) | pkt[offset + 2]
        if val >= 0x800000:
            val -= 0x1000000
        channels.append(val * SCALE_FACTOR * 1e6)
    counter = pkt[20]
    return channels, counter


def find_packets(buf: bytes):
    """Extract packets from buffer. Returns (packets_list, remaining_buffer)."""
    packets = []
    i = 0
    while i < len(buf) - (PAYLOAD_SIZE + 2):
        if buf[i] == 0xAB and buf[i + 1] == 0x55:
            end = i + 2 + PAYLOAD_SIZE
            if end + 2 <= len(buf):
                if buf[end] == 0xAB and buf[end + 1] == 0x55:
                    payload = buf[i + 2:end]
                    if payload[1] == LENGTH_BYTE:
                        packets.append(payload)
                    i = end
                    continue
        i += 1
    return packets, buf[i:]


def stream(port_path: str, stream_name: str = "BCIduino"):
    try:
        from pylsl import StreamInfo, StreamOutlet
    except ImportError:
        print("pylsl not installed. Install with: pip install pylsl")
        print("Running in print-only mode.")
        StreamInfo = None

    ser = serial.Serial(port_path, BAUD_RATE, timeout=2)
    ser.reset_input_buffer()
    time.sleep(0.5)

    print(f"Connected to {port_path} at {BAUD_RATE} baud")
    print(f"Channels: {NUM_CHANNELS}, Packet size: {PACKET_SIZE}")

    # Measure sample rate over 2 seconds
    print("Measuring sample rate...")
    ser.reset_input_buffer()
    time.sleep(0.2)
    count = 0
    start = time.time()
    buf = b""
    while (time.time() - start) < 2.0:
        waiting = ser.in_waiting
        if waiting > 0:
            buf += ser.read(waiting)
        else:
            time.sleep(0.005)
        pkts, buf = find_packets(buf)
        count += len(pkts)
    elapsed = time.time() - start
    sample_rate = count / elapsed if elapsed > 0 and count > 0 else 250.0
    print(f"Sample rate: {sample_rate:.1f} Hz ({count} packets in {elapsed:.1f}s)")

    # Flush and reset for clean streaming
    ser.reset_input_buffer()
    buf = b""
    time.sleep(0.1)

    # Create LSL outlet
    outlet = None
    if StreamInfo:
        info = StreamInfo(stream_name, "EEG", NUM_CHANNELS, sample_rate,
                          "float32", "bciduino-v2")
        outlet = StreamOutlet(info)
        print(f"Publishing LSL stream '{stream_name}' ({NUM_CHANNELS}ch @ {sample_rate:.0f}Hz)")

    # Main streaming loop
    print("Streaming. Press Ctrl+C to stop.\n")
    total_packets = 0
    drops = 0
    last_counter = -1
    last_report = time.time()
    buf = b""
    channels = [0.0] * NUM_CHANNELS

    while True:
        waiting = ser.in_waiting
        if waiting > 0:
            buf += ser.read(waiting)
        else:
            time.sleep(0.002)

        pkts, buf = find_packets(buf)
        for pkt in pkts:
            channels, counter = parse_packet(pkt)

            if last_counter >= 0:
                expected = (last_counter + 1) % 256
                if counter != expected:
                    drops += 1
            last_counter = counter
            total_packets += 1

            if outlet:
                outlet.push_sample(channels)

        # Periodic status
        now = time.time()
        if now - last_report >= 5.0 and total_packets > 0:
            print(f"  [{total_packets} pkts, {drops} drops] "
                  f"Ch1={channels[0]:>8.1f}µV  Ch2={channels[1]:>8.1f}µV")
            last_report = now


def main():
    port_path = find_port()
    stream_name = os.environ.get("LSL_STREAM_NAME", "BCIduino")

    signal.signal(signal.SIGINT, lambda *_: sys.exit(0))

    try:
        stream(port_path, stream_name)
    except serial.SerialException as e:
        print(f"Serial error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
