# PulseGlass

A transparent, always-on-top heart rate overlay for Windows desktop. Connects to BLE heart rate monitors (Mi Band, etc.) and displays real-time BPM with animated zone feedback. 100% local, zero cloud dependency.

[中文文档](README.md)

![demo1](docs/demo1.png)
![demo2](docs/demo2.png)

## Features

- Real-time heart rate display via BLE (Bluetooth Low Energy)
- Auto-discovery of heart rate devices — no manual pairing needed
- 4 built-in skins: Default, HypeRate, Pixel, Rainbow
- 3 display modes: Classic, Data Panel, Minimal
- Zone-based animations: breathing, heartbeat pulse, glow, shake
- Draggable, frameless, always-on-top overlay
- Adjustable zoom (50%–200%)
- Right-click context menu for quick switching
- 100% local — no accounts, no cloud, no data collection

## Prerequisites

- Windows 10/11 with Bluetooth
- Python 3.10+
- A BLE heart rate monitor (e.g. Mi Band 6/7/8/9/10)

## Installation

```bash
git clone https://github.com/Ka9e12/pulseglass.git
cd pulseglass
pip install -e .
```

For development (includes test dependencies):

```bash
pip install -e ".[dev]"
```

## Usage

**1. Enable heart rate broadcast on your band**

- Mi Band 9/10: Settings → Heart Rate Sharing → On
- Mi Band 6/7/8: Zepp Life app → Device → Heart Rate Broadcast → On

**2. Launch**

```bash
python -m pulseglass
```

This runs the entry point `src/pulseglass/__main__.py`. The overlay will auto-scan and connect to nearby bands broadcasting heart rate data.

**3. Interact**

- **Left-click drag** to move the overlay
- **Right-click** for context menu: switch skin / display mode / zoom / reconnect / exit
- **Ctrl+C** to quit

## Configuration

Copy the example config and edit:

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

| Field | Description |
|-------|-------------|
| `mac_address` | Device MAC address. Leave empty for auto-scan. Use `python scan_devices.py` to discover. |
| `scan_timeout` | BLE scan duration in seconds |
| `reconnect_interval` | Reconnection attempt interval |
| `opacity` | Overlay transparency (0.0–1.0) |
| `default_x/y` | Initial overlay position |
| `fixed_zones` | Zone thresholds: Zone 1 (< zone1_max), Zone 2–4 (between thresholds), Zone 5 (≥ zone4_max) |

## Tech Stack

- **UI**: PyQt5 (frameless, translucent overlay)
- **BLE**: bleak + WinRT backend
- **Packaging**: PyInstaller (`pulseglass.spec`)

## Project Structure

```
pulseglass/
├── src/pulseglass/
│   ├── ble/            # BLE scanning, connection, heart rate parsing
│   ├── ui/             # Overlay window, skins, display modes
│   ├── core/           # Config, zone state machine
│   ├── app.py          # Main app (BLE ↔ UI bridge)
│   └── __main__.py     # Entry point
├── assets/fonts/       # Bundled fonts (SIL OFL)
├── tests/              # pytest test suite
├── config.example.json
├── pulseglass.spec     # PyInstaller build spec
└── pyproject.toml
```

## Building

```bash
pip install pyinstaller
pyinstaller pulseglass.spec
```

Output is in `dist/pulseglass/`.

## License

This project is licensed under the [MIT License](LICENSE).

Bundled fonts in `assets/fonts/` are licensed under the [SIL Open Font License 1.1](assets/fonts/LICENSES.txt).
