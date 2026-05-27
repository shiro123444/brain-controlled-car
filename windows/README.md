# Windows 端 — 官方原始代码

此目录包含比赛官方提供的原始代码，未做修改。

## 文件说明

```
windows/
├── BCIduino_500hz.py               # BCIduino 脑电板驱动（8ch, 500Hz, LSL推流）
├── class_ssvep_control_tello/
│   ├── model.py                    # 官方FBCCA算法（3子带，4谐波）
│   ├── ssvep_car.py                # PsychoPy 脑控小车主程序
│   ├── offline_classify.py         # 比赛离线8类分类脚本
│   ├── lsl_received_data.py        # LSL 脑电数据接收
│   └── requirements.txt            # Python 依赖
└── Brduino用户使用手册 v2.1.pdf     # 硬件手册
```

## 环境要求

- Windows 10/11
- Python 3.9+
- 蓝牙串口（COM 端口）

## 使用方法

### 1. 启动脑电数据流

```bash
python BCIduino_500hz.py
```

### 2. 运行脑控小车

```bash
cd class_ssvep_control_tello
python ssvep_car.py
```

在弹出的对话框中填写小车蓝牙 COM 端口号（如 `COM4`）。

### 3. 比赛离线分类

```bash
cd class_ssvep_control_tello
python offline_classify.py --data_dir ./competition_data --output results.txt --fs 500
```

## 打包为 exe

```bash
cd class_ssvep_control_tello
pyinstaller -i cc.ico -F ssvep_car.py lsl_received_data.py model.py
```
