#!/usr/bin/env python3
"""SSVEP Brain-Controlled Car (v2) - pygame-based.

Displays 6 flickering stimuli at 8-13Hz, collects EEG via LSL,
classifies using FBCCA, and sends commands to WHEELTEC car via Bluetooth serial.

Usage:
    1. Start bci_lsl_bridge_v2.py first
    2. Run: CAR_PORT=/dev/rfcomm0 python3 ssvep_car_v2.py

Environment variables:
    CAR_PORT        - Serial port for car (default: /dev/rfcomm0)
    BCI_SAMPLE_RATE - EEG sample rate (default: 273)
    SSVEP_WIDTH     - Display width (default: 1920)
    SSVEP_HEIGHT    - Display height (default: 1080)
    SSVEP_FULLSCREEN - Fullscreen mode (default: 1)
"""

import os
import sys
import time
import multiprocessing
import numpy as np
import pandas as pd
import serial
import pygame

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
from lsl_received_data import lsl_received

FREQS = np.array([8.0, 9.0, 10.0, 11.0, 12.0, 13.0])
PHASES = np.array([0, 0.15, 0.3, 0.45, 0.60, 0.75])
LABELS = ['亮灯', '前进', '左转', '右转', '后退', '鸣笛']
NUM_STIMULI = 6
TRIAL_DURATION = 5.0
CUE_DURATION = 1.0

CMD_MAP = {
    1: b'5',  # 亮灯
    2: b'2',  # 前进
    3: b'3',  # 左转
    4: b'4',  # 右转
    5: b'1',  # 后退
    6: b'6',  # 鸣笛
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 80, 80)
GRAY = (60, 60, 60)


def get_stim_positions(w, h):
    """Compute 6 stimulus positions arranged around the screen."""
    cx, cy = w // 2, h // 2
    margin_x, margin_y = w // 5, h // 5
    return [
        (margin_x, margin_y),           # 亮灯 - top left
        (cx, margin_y),                  # 前进 - top center
        (margin_x, cy),                  # 左转 - middle left
        (w - margin_x, cy),             # 右转 - middle right
        (cx, h - margin_y),             # 后退 - bottom center
        (w - margin_x, margin_y),       # 鸣笛 - top right
    ]


def draw_stim(screen, font, positions, amplitudes, stim_size):
    """Draw flickering stimuli at given brightness amplitudes."""
    for i in range(NUM_STIMULI):
        brightness = int(np.clip((amplitudes[i] + 1) / 2 * 255, 0, 255))
        color = (brightness, brightness, brightness)
        x, y = positions[i]
        rect = pygame.Rect(x - stim_size // 2, y - stim_size // 2, stim_size, stim_size)
        pygame.draw.rect(screen, color, rect)
        label = font.render(LABELS[i], True, RED if brightness < 128 else BLACK)
        label_rect = label.get_rect(center=(x, y))
        screen.blit(label, label_rect)


def main():
    car_port = os.environ.get("CAR_PORT", "/dev/rfcomm0")
    sample_rate = int(os.environ.get("BCI_SAMPLE_RATE", "273"))
    width = int(os.environ.get("SSVEP_WIDTH", "1920"))
    height = int(os.environ.get("SSVEP_HEIGHT", "1080"))
    fullscreen = os.environ.get("SSVEP_FULLSCREEN", "1") not in ("0", "false", "no")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(base_dir, "eeg_data")
    os.makedirs(save_path, exist_ok=True)

    queue = multiprocessing.Queue()
    process = multiprocessing.Process(target=lsl_received, args=(queue, save_path))
    process.start()

    ser = serial.Serial(car_port, 9600)
    print(f"小车已连接: {car_port}")

    pygame.init()
    pygame.font.init()

    flags = pygame.FULLSCREEN if fullscreen else 0
    screen = pygame.display.set_mode((width, height), flags)
    pygame.display.set_caption("SSVEP 脑控小车")
    clock = pygame.time.Clock()

    font_path = None
    for p in ["/usr/share/fonts/wqy-zenhei-fonts/wqy-zenhei.ttc",
              "/usr/share/fonts/google-noto-sans-cjk-vf-fonts/NotoSansCJK-VF.ttc",
              "/usr/share/fonts/google-droid-sans-fonts/DroidSansFallbackFull.ttf"]:
        if os.path.exists(p):
            font_path = p
            break

    font = pygame.font.Font(font_path, 36) if font_path else pygame.font.SysFont("sans", 36)
    big_font = pygame.font.Font(font_path, 48) if font_path else pygame.font.SysFont("sans", 48)

    positions = get_stim_positions(width, height)
    stim_size = min(width, height) // 5

    # --- Welcome screen ---
    show_welcome(screen, big_font, font, width, height)

    # --- Main trial loop ---
    result = 0
    running = True
    while running:
        # Cue phase: show which command was last recognized
        if result > 0:
            show_cue(screen, font, big_font, width, height, result, positions, stim_size)

        # Stimulation phase: flicker for TRIAL_DURATION seconds
        queue.put("start-1")
        frame_count = 0
        start_time = time.time()

        while time.time() - start_time < TRIAL_DURATION:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                    break
            if not running:
                break

            screen.fill(BLACK)
            t = time.time() - start_time
            amplitudes = np.sin(2 * np.pi * FREQS * t + PHASES * np.pi)
            draw_stim(screen, font, positions, amplitudes, stim_size)
            pygame.display.flip()
            clock.tick(90)
            frame_count += 1

        if not running:
            break

        # Signal LSL receiver to stop collecting
        queue.put("ending")
        time.sleep(0.5)

        # Classify
        result = classify_trial(save_path, sample_rate)
        if result > 0:
            print(f"识别结果: {result} → {LABELS[result - 1]}")
            cmd = CMD_MAP.get(result)
            if cmd:
                ser.write(cmd)
                time.sleep(0.3)
                ser.write(b'7')  # stop after brief movement

    # Cleanup
    queue.put("del")
    process.join(timeout=3)
    ser.close()
    pygame.quit()
    print("程序结束")


def show_welcome(screen, big_font, font, width, height):
    """Show welcome screen, wait for SPACE to start."""
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)

        screen.fill(BLACK)
        title = big_font.render("SSVEP 脑控小车", True, WHITE)
        hint = font.render("按 空格 开始  |  按 ESC 退出", True, GRAY)
        screen.blit(title, title.get_rect(center=(width // 2, height // 2 - 40)))
        screen.blit(hint, hint.get_rect(center=(width // 2, height // 2 + 40)))
        pygame.display.flip()
        pygame.time.wait(50)


def show_cue(screen, font, big_font, width, height, result, positions, stim_size):
    """Show last classification result for CUE_DURATION seconds."""
    start = time.time()
    while time.time() - start < CUE_DURATION:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit(0)

        screen.fill(BLACK)
        amplitudes = np.zeros(NUM_STIMULI)
        draw_stim(screen, font, positions, amplitudes, stim_size)
        msg = big_font.render(f"指令: {LABELS[result - 1]}", True, RED)
        screen.blit(msg, msg.get_rect(center=(width // 2, height // 2)))
        pygame.display.flip()
        pygame.time.wait(16)


def classify_trial(save_path, sample_rate):
    """Load collected EEG data and run FBCCA classification with adaptive window."""
    csv_path = os.path.join(save_path, "temp.csv")
    try:
        np_array = pd.read_csv(csv_path).to_numpy()
    except Exception as e:
        print(f"读取EEG数据失败: {e}")
        return 0

    data_len = np_array.shape[0]
    needed = 4 * sample_rate
    if data_len < needed:
        print(f"数据不足: {data_len} < {needed}")
        return 0

    np_array = np_array[data_len - needed:data_len, 0:6]
    np_array = np_array.T
    np_array = model.resample_eeg_data(np_array, 250 * 4)

    print(f"识别数据形状: {np_array.shape}")
    result, time_used, confidence = model.fbcca_classify(np_array, adaptive=True)

    if confidence < 1.15:
        print(f"置信度不足 ({confidence:.2f} < 1.15)，拒识")
        return 0

    print(f"结果: {result} ({LABELS[result-1]}) | 用时: {time_used:.1f}s | 置信度: {confidence:.2f}")
    return result


if __name__ == '__main__':
    multiprocessing.freeze_support()
    main()
