# Linux/麒麟系统适配说明

这个目录是比赛代码的 Linux/麒麟适配版本，原始压缩包保持不变。

## 已适配内容

- `bci_lsl_bridge_v2.py`：将 BCIduino 串口脑电数据发布为 LSL 流（6ch 24-bit，460800 baud），通过环境变量配置端口与流名称。
- `car/ssvep_car.py`：支持 `/dev/rfcomm0`、`/dev/ttyUSB0` 等 Linux 串口路径，自动创建数据目录，显示器参数改为环境变量。
- `tello/ssvep_tello.py`：自动创建数据目录，显示器参数改为环境变量。
- Linux 下不使用原来的 Windows `.exe`，直接运行 Python 源码。

## 环境建议

建议使用 Python 3.10 或 3.11。PsychoPy 对最新版 Python 支持通常滞后，Python 3.14 不适合作为比赛环境。
当前机器已用 Python 3.12 建好 `linux_adapted/.venv`，依赖可以正常导入；如果在麒麟系统重装，优先选 3.10/3.11 会更省时间。

```bash
cd linux_adapted
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-linux.txt
```

如果需要通过 Clash 下载依赖：

```bash
HTTP_PROXY=http://127.0.0.1:7897 HTTPS_PROXY=http://127.0.0.1:7897 ALL_PROXY=http://127.0.0.1:7897 pip install -r requirements-linux.txt
```

麒麟系统上如果安装 PsychoPy 报缺少 native library，需要补齐 OpenGL、GTK/wxPython、音频相关系统依赖。实际包名取决于麒麟版本。
启动脚本会自动优先使用 `.venv/bin/python`，并把 PsychoPy 配置目录放在 `linux_adapted/.runtime/home`，避免比赛现场账号的 home 目录权限或 PyQt/Qt 系统库冲突影响运行。

安装后可先做环境检查：

```bash
./.venv/bin/python scripts/check_env.py
```

## 1. 启动脑电 LSL 数据流

先查看串口：

```bash
python bci_lsl_bridge.py --list-ports
```

USB 串口示例：

```bash
BCIDUINO_PORT=/dev/ttyUSB0 BCI_SAMPLE_RATE=500 bash scripts/run_bci_lsl.sh
```

蓝牙串口示例：

```bash
BCIDUINO_PORT=/dev/rfcomm0 bash scripts/run_bci_lsl.sh
```

这个程序会发布名为 `BCIduino`、类型为 `EEG` 的 LSL 流。小车和无人机程序都依赖这个流。

## 2. 启动脑控小车

先保证 `run_bci_lsl.sh` 已经在另一个终端运行，再启动小车程序：

```bash
CAR_PORT=/dev/rfcomm0 bash scripts/run_car.sh
```

显示器参数可以这样覆盖：

```bash
SSVEP_SCREEN=0 SSVEP_WIDTH=1920 SSVEP_HEIGHT=1080 SSVEP_FULLSCREEN=1 bash scripts/run_car.sh
```

## 分类号/指令映射（Linux/Windows 一致）

小车 6 类控制时，FBCCA 的输出分类号 `result` 与频率/指令/动作对应关系如下（该表与 Windows 端 [class_ssvep_control_car-2.0/class_ssvep_control_tello/ssvep_car.py](../class_ssvep_control_car-2.0/class_ssvep_control_tello/ssvep_car.py) 一致）：

| `result` | 频率 | 指令 | 小车动作 | Arduino 串口字节（`ser.write(...)`） |
|---:|---:|---|---|---|
| 1 | 8Hz | 亮灯 | LED 亮 1 秒 | `b'5'` |
| 2 | 9Hz | 前进 | 前进 500ms | `b'2'` |
| 3 | 10Hz | 左转 | 左转 90° | `b'3'` |
| 4 | 11Hz | 右转 | 右转 90° | `b'4'` |
| 5 | 12Hz | 后退 | 后退 500ms | `b'1'` |
| 6 | 13Hz | 鸣笛 | 蜂鸣器响 1 秒 | `b'6'` |

Tello 无人机 8 类控制时（仅供参考），`result=1..8` 对应：上升 / 前进 / 起飞 / 左转 / 右转 / 降落 / 后退 / 下降，详见 `linux_adapted/tello/ssvep_tello.py`。

## 3. 启动 Tello 无人机

先让电脑连接 Tello 的 Wi-Fi，然后运行：

```bash
bash scripts/run_tello.sh
```

## 规则里“麒麟系统加分”是什么意思

`CRAIC2026-比赛规则-线上 (1).pdf` 的 PDF 第 410 页写的是：

> 麒麟操作系统集成任务（可选/加分项）

结合该段完整表述，它的意思不是“电脑装了麒麟就自动加分”，而是参赛队可以选择把机器人控制系统迁移到麒麟操作系统，并在比赛/报告中证明：

- 系统运行稳定；
- 脑电采集、LSL 传输、分类识别、机器人控制具备实时性；
- 串口/蓝牙驱动、显示刺激、Python 环境和控制逻辑完成国产系统适配；
- 技术报告说明系统架构、驱动适配、控制逻辑实现等内容。

对当前项目来说，最有说服力的加分证据是：在麒麟系统上运行 `bci_lsl_bridge_v2.py`（或 `bash scripts/run_bci_lsl.sh`）和 `car/ssvep_car.py`，记录实际串口设备、LSL 数据流状态、控制延迟和连续运行稳定性，并把截图/日志放进技术报告。
