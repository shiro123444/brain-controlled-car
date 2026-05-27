# SSVEP 脑控智能小车

基于稳态视觉诱发电位（SSVEP）的脑机接口控制小车系统，用于 CRAIC2026 第28届中国机器人及人工智能大赛。

支持 Windows 和 Linux/麒麟 双平台运行。

## 系统架构

```
脑电帽 → BCIduino放大器 → 蓝牙/USB → 电脑(LSL数据流)
                                        ↓
                              闪烁刺激 + FBCCA算法识别
                                        ↓
                              蓝牙串口 → Arduino Nano → 小车电机
```

## 项目结构

```
├── linux/                          # Linux/麒麟系统适配（改进版）
│   ├── bridge/
│   │   ├── bci_lsl_bridge.py       # BCIduino LSL桥接（兼容旧协议）
│   │   └── bci_lsl_bridge_v2.py    # BCIduino LSL桥接 v2（6ch 24-bit, 460800baud）
│   ├── car/
│   │   ├── model.py                # 改进版FBCCA算法（5子带SOS+自适应窗口）
│   │   ├── ssvep_car.py            # PsychoPy版脑控小车（环境变量配置）
│   │   ├── ssvep_car_v2.py         # pygame版脑控小车（无PsychoPy依赖）
│   │   └── lsl_received_data.py    # LSL数据接收
│   ├── tello/
│   │   ├── ssvep_tello.py          # 脑控无人机
│   │   ├── fbcca.py                # 8类FBCCA（无人机用）
│   │   └── lsl_received_data.py    # LSL数据接收
│   ├── scripts/
│   │   ├── common.sh               # 公共环境设置
│   │   ├── run_bci_lsl.sh          # 启动脑电数据流
│   │   ├── run_car.sh              # 启动脑控小车
│   │   ├── run_tello.sh            # 启动脑控无人机
│   │   └── check_env.py            # 环境检查工具
│   ├── requirements.txt            # Linux依赖
│   ├── README.md                   # Linux使用说明
│   └── TOPOLOGY.md                 # 系统拓扑与设备连接
├── windows/                        # Windows原始版本
│   └── class_ssvep_control_tello/
│       ├── model.py                # 原始FBCCA算法
│       ├── ssvep_car.py            # PsychoPy脑控小车
│       ├── lsl_received_data.py    # LSL数据接收
│       └── requirements.txt        # Windows依赖
├── class_ssvep_control_car-2.0/    # 原始代码（含离线分类）
│   └── class_ssvep_control_tello/
│       ├── offline_classify.py     # 比赛离线8类分类脚本
│       └── ...
├── sketch_nov14a/
│   └── sketch_nov14a.ino           # Arduino小车固件
├── BCIduino_500hz.py               # BCIduino脑电板驱动（Windows, LSL推流）
└── Brduino用户使用手册 v2.1.pdf     # 硬件手册
```

## 算法改进（Linux版）

相比原始 Windows 版本，Linux 适配版在算法层面做了以下改进：

| 特性 | 原始版本 | 改进版本 |
|------|----------|----------|
| 滤波器组 | 3子带，BA系数 | 5子带，SOS实现（数值稳定） |
| 谐波数 | 4 | 5 |
| 相位编码 | 不支持 | 支持联合频率-相位编码 |
| 自适应识别 | 固定4秒窗口 | 2-4秒动态窗口，置信度达标即输出 |
| 工频滤波 | 无 | 50Hz陷波滤波器 |
| 拒识机制 | 无 | 置信度比值 < 1.15 时拒识 |
| 接口 | 全局函数 | SSVEPClassifier 类封装 |

## 控制指令

| 频率 | 指令 | 小车动作 | Arduino字节 |
|------|------|----------|-------------|
| 8Hz | 亮灯 | LED亮1秒 | `b'5'` |
| 9Hz | 前进 | 前进500ms | `b'2'` |
| 10Hz | 左转 | 左转90° | `b'3'` |
| 11Hz | 右转 | 右转90° | `b'4'` |
| 12Hz | 后退 | 后退500ms | `b'1'` |
| 13Hz | 鸣笛 | 蜂鸣器响1秒 | `b'6'` |

## 快速开始

### Windows

```bash
cd windows/class_ssvep_control_tello
pip install -r requirements.txt
python ../../BCIduino_500hz.py        # 终端1：启动脑电流
python ssvep_car.py                   # 终端2：启动脑控
```

### Linux/麒麟

```bash
cd linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 终端1：启动脑电LSL数据流
BCIDUINO_PORT=/dev/ttyUSB0 bash scripts/run_bci_lsl.sh

# 终端2：启动脑控小车
CAR_PORT=/dev/rfcomm0 bash scripts/run_car.sh
```

详细说明见 [linux/README.md](linux/README.md)。

### 烧录小车固件

```bash
arduino-cli compile --fqbn arduino:avr:nano sketch_nov14a/
arduino-cli upload -p /dev/ttyUSB0 --fqbn arduino:avr:nano sketch_nov14a/
```

注意：烧录时需断开蓝牙模块的TX线。

### 比赛离线分类

```bash
cd class_ssvep_control_car-2.0/class_ssvep_control_tello
python offline_classify.py --data_dir ./competition_data --output results.txt --fs 500
```

## 硬件要求

- **脑电放大器**: BCIduino（6/8通道，~273Hz/500Hz，蓝牙/USB）
- **小车**: Arduino Nano + 蓝牙模块(HC-05/06) + 双电机驱动
- **显示器**: 1920×1080，60Hz刷新率

## 比赛信息

- 比赛: CRAIC2026 脑机与智能应急处置机器人
- 场地: 3000mm×3000mm 迷宫赛道
- 时限: 8分钟
- 评分: 现场脑控任务(60%) + 算法分类任务(40%)
- 加分项: 麒麟操作系统集成

## License

MIT
