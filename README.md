# SSVEP 脑控智能小车

基于稳态视觉诱发电位（SSVEP）的脑机接口控制小车系统，用于 CRAIC2026 第28届中国机器人及人工智能大赛。

## 系统架构

```
脑电帽 → BCIduino放大器 → 蓝牙 → 电脑(LSL数据流)
                                        ↓
                              PsychoPy闪烁刺激 + FBCCA算法识别
                                        ↓
                              蓝牙串口 → Arduino Nano → 小车电机
```

## 项目结构

```
├── class_ssvep_control_car-2.0/
│   └── class_ssvep_control_tello/
│       ├── model.py              # SSVEP分类算法（优化版FBCCA）
│       ├── ssvep_car.py          # 主控程序（PsychoPy刺激+脑控）
│       ├── offline_classify.py   # 比赛离线8类分类脚本
│       ├── lsl_received_data.py  # LSL脑电数据接收
│       └── requirements.txt      # Python依赖
├── sketch_nov14a/
│   └── sketch_nov14a.ino        # Arduino小车固件
├── BCIduino_500hz.py            # BCIduino脑电板驱动（LSL推流）
└── Brduino用户使用手册 v2.1.pdf   # 硬件手册
```

## 算法特点

| 特性 | 说明 |
|------|------|
| 算法 | Filter-Bank CCA（FBCCA） |
| 滤波器组 | 5个子带，SOS实现（数值稳定） |
| 谐波数 | 5 |
| 相位编码 | 支持联合频率-相位编码 |
| 自适应识别 | 2-4秒动态窗口，置信度达标即输出 |
| 目标频率 | 6类：8-13Hz（小车控制） / 8类：8-15Hz（比赛算法任务） |

## 控制指令

| 频率 | 指令 | 小车动作 |
|------|------|----------|
| 8Hz | 亮灯 | LED亮1秒 |
| 9Hz | 前进 | 前进500ms |
| 10Hz | 左转 | 左转90° |
| 11Hz | 右转 | 右转90° |
| 12Hz | 后退 | 后退500ms |
| 13Hz | 鸣笛 | 蜂鸣器响1秒 |

## 快速开始

### 环境安装

```bash
cd class_ssvep_control_car-2.0/class_ssvep_control_tello
pip install -r requirements.txt
```

### 1. 烧录小车固件

```bash
arduino-cli compile --fqbn arduino:avr:nano sketch_nov14a/
arduino-cli upload -p COM4 --fqbn arduino:avr:nano sketch_nov14a/
```

注意：烧录时需断开蓝牙模块的TX线。

### 2. 启动脑电数据流

```bash
python BCIduino_500hz.py
```

### 3. 运行脑控程序

```bash
cd class_ssvep_control_car-2.0/class_ssvep_control_tello
python ssvep_car.py
```

### 4. 比赛离线分类

```bash
python offline_classify.py --data_dir ./competition_data --output results.txt --fs 500
```

## 硬件要求

- **脑电放大器**: BCIduino（8通道，500Hz，蓝牙）
- **小车**: Arduino Nano + 蓝牙模块(HC-05/06) + 双电机驱动
- **显示器**: 1920×1080，60Hz刷新率

## 比赛信息

- 比赛: CRAIC2026 脑机与智能应急处置机器人
- 场地: 3000mm×3000mm 迷宫赛道
- 时限: 8分钟
- 评分: 现场脑控任务(60%) + 算法分类任务(40%)

## License

MIT
