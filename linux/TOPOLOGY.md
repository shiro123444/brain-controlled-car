# BCI 脑控小车系统拓扑

## 信号链路

```
脑电帽(6ch) ──有线──→ BCIduino放大器 ──蓝牙──→ USB Dongle(/dev/ttyUSB0, 460800baud)
                                                         │
                                                     ┌───┴───┐
                                                     │  电脑   │
                                                     │        │
                                                     │ 1. bci_lsl_bridge_v2.py (采集EEG→LSL流)
                                                     │ 2. ssvep_car.py (SSVEP分析→控制指令)
                                                     └───┬───┘
                                                         │
小车(WHEELTEC) ←──蓝牙(/dev/rfcomm0, 9600baud)──────────┘
```

## 设备清单

| 设备 | 连接方式 | 端口 | 波特率 | 备注 |
|------|----------|------|--------|------|
| BCIduino 脑电放大器 | USB Dongle (CH341) | /dev/ttyUSB0 | 460800 | 6通道, 24-bit, ~273Hz |
| WHEELTEC 小车 | 蓝牙 rfcomm | /dev/rfcomm0 | 9600 | 命令: '1'-'7' |

## BCIduino 数据包格式

```
同步标记: AB 55
包体(22字节): [type] [0x18] [Ch1_H Ch1_M Ch1_L] ... [Ch6_H Ch6_M Ch6_L] [counter] [status]
```

- type: 0x02 或 0x03
- 通道数据: 6通道 × 3字节 (24-bit有符号, 大端序)
- counter: 0-255 递增采样计数器
- 采样率: ~273 Hz

## 启动顺序

1. 连接小车蓝牙: `sudo rfcomm connect 0 7A:A7:1A:07:10:CD 1`
2. 启动 EEG 数据流: `python3 bci_lsl_bridge_v2.py`
3. 启动脑控程序: `CAR_PORT=/dev/rfcomm0 python3 car/ssvep_car.py`
