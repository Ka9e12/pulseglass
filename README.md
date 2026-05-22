# PulseGlass (心率琉璃窗)

Windows 桌面心率悬浮监测器。100% 本地运行，零云端依赖。

## 快速开始

```bash
# 安装依赖
py -m pip install -e ".[dev]"

# 运行
py -m pulseglass

# 测试
py -m pytest tests/ -v
```

## 项目结构

```
pulseglass/
├── src/pulseglass/
│   ├── ble/          # BLE 数据后端
│   ├── ui/           # PyQt5 前端
│   └── core/         # 配置与状态机
├── tests/            # 测试
├── config.json       # 用户配置
└── pyproject.toml
```

## 配置

编辑 `config.json` 自定义心率区间阈值、UI 透明度等参数。
