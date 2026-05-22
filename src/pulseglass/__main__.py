"""PulseGlass 入口点。支持 `py -m pulseglass` 启动。"""


def main():
    print(f"PulseGlass v{__import__('pulseglass').__version__}")
    print("正在初始化...")


if __name__ == "__main__":
    main()
