# Windows 端 SSVEP 脑控小车

原始 Windows 版本代码，基于 PsychoPy + FBCCA 算法。

## 环境要求

- Windows 10/11
- Python 3.9+
- 蓝牙串口（COM 端口）

## 安装

```bash
cd class_ssvep_control_tello
pip install -r requirements.txt
```

## 使用

### 1. 启动脑电数据流

```bash
python ../../BCIduino_500hz.py
```

### 2. 运行脑控小车

```bash
python ssvep_car.py
```

在弹出的对话框中填写小车蓝牙 COM 端口号（如 `COM4`）。

## 文件说明

| 文件 | 说明 |
|------|------|
| `model.py` | FBCCA 分类算法（原始版本，3子带，4谐波） |
| `ssvep_car.py` | 主控程序（PsychoPy 闪烁刺激 + 脑控） |
| `lsl_received_data.py` | LSL 脑电数据接收 |
| `requirements.txt` | Python 依赖 |

## 打包为 exe

```bash
pyinstaller -i cc.ico -F ssvep_car.py lsl_received_data.py model.py
```
