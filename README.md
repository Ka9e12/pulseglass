# PulseGlass（心率琉璃窗）

Windows 桌面心率悬浮监测器。通过蓝牙连接心率设备（小米手环等），实时显示 BPM 并根据心率区间展示动画效果。100% 本地运行，零云端依赖。

[English](README_en.md)

![demo1](docs/demo1.png)
![demo2](docs/demo2.png)

## 功能特性

- 通过 BLE（低功耗蓝牙）实时显示心率
- 自动扫描心率设备，无需手动配对
- 4 款内置皮肤：Default、HypeRate、Pixel、Rainbow
- 3 种显示模式：Classic、Data Panel、Minimal
- 基于心率区间的动画：呼吸、心跳脉冲、发光、震动
- 可拖动、无边框、置顶悬浮窗
- 缩放调节（50%–200%）
- 右键菜单快速切换
- 100% 本地运行，无需账号、无云端、不收集数据

## 环境要求

- Windows 10/11，支持蓝牙
- Python 3.10+
- BLE 心率设备（如小米手环 6/7/8/9/10）

## 安装

```bash
git clone https://github.com/Ka9e12/pulseglass.git
cd pulseglass
pip install -e .
```

开发模式（含测试依赖）：

```bash
pip install -e ".[dev]"
```

## 使用

**1. 在手环上开启心率广播**

- 小米手环 9/10：手环 设置 → 心率共享 → 打开
- 小米手环 6/7/8：手机小米运动健康 App → 设备页 → 心率广播 → 开启

**2. 启动**

```bash
python -m pulseglass
```

即运行入口文件 `src/pulseglass/__main__.py`，启动后自动扫描并连接附近正在广播心率的手环。

**3. 操作**

- **左键拖动** 悬浮窗
- **右键菜单**：切换皮肤 / 显示模式 / 缩放 / 重连 / 退出
- **Ctrl+C** 退出

## 配置

复制示例配置并编辑：

```bash
cp config.example.json config.json
```

```json
{
    "device": {
        "mac_address": ""
    },
    "ble": {
        "scan_timeout": 10.0,
        "reconnect_interval": 5.0
    },
    "ui": {
        "opacity": 0.85,
        "default_x": 50,
        "default_y": 50
    },
    "fixed_zones": {
        "zone1_max": 75,
        "zone2_max": 95,
        "zone3_max": 115,
        "zone4_max": 130
    }
}
```

| 字段 | 说明 |
|------|------|
| `mac_address` | 设备 MAC 地址，留空则自动扫描。可用 `python scan_devices.py` 扫描获取 |
| `scan_timeout` | BLE 扫描时长（秒） |
| `reconnect_interval` | 重连间隔（秒） |
| `opacity` | 悬浮窗透明度（0.0–1.0） |
| `default_x/y` | 悬浮窗初始位置 |
| `fixed_zones` | 区间阈值：Zone 1（< zone1_max）、Zone 2–4（阈值之间）、Zone 5（≥ zone4_max） |

## 心率区间

| 区间 | BPM 范围 |
|------|----------|
| Zone 1 | < 75 |
| Zone 2 | 75 ~ 94 |
| Zone 3 | 95 ~ 114 |
| Zone 4 | 115 ~ 129 |
| Zone 5 | ≥ 130 |

可在 `config.json` 中自定义阈值。

## 技术栈

- **UI**：PyQt5（无边框透明悬浮窗）
- **蓝牙**：bleak + WinRT 后端
- **打包**：PyInstaller（`pulseglass.spec`）

## 项目结构

```
pulseglass/
├── src/pulseglass/
│   ├── ble/            # BLE 扫描、连接、心率解析
│   ├── ui/             # 悬浮窗、皮肤、显示模式
│   ├── core/           # 配置、区间状态机
│   ├── app.py          # 主应用（BLE ↔ UI 桥接）
│   └── __main__.py     # 入口
├── assets/fonts/       # 内置字体（SIL OFL 协议）
├── tests/              # 测试
├── config.example.json
├── pulseglass.spec     # PyInstaller 打包配置
└── pyproject.toml
```

## 打包

```bash
pip install pyinstaller
pyinstaller pulseglass.spec
```

输出在 `dist/pulseglass/`。

## 许可证

本项目基于 [MIT 协议](LICENSE) 开源。

内置字体位于 `assets/fonts/`，基于 [SIL Open Font License 1.1](assets/fonts/LICENSES.txt) 协议。
