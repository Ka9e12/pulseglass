"""悬浮窗视觉演示：显示一个模拟心率变化的悬浮窗。

用法: py demo_overlay.py
按 Ctrl+C 退出。
"""

import sys
import random

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from pulseglass.ui.overlay import OverlayWindow


def main():
    app = QApplication(sys.argv)

    window = OverlayWindow()
    window.move(50, 50)
    window.show()

    bpm = 72

    def tick():
        nonlocal bpm
        bpm = max(50, min(170, bpm + random.randint(-8, 8)))
        window.update_bpm(bpm)

    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(1000)

    print("PulseGlass 悬浮窗演示已启动")
    print("心率将每秒随机波动，观察窗口颜色和字号变化")
    print("按 Ctrl+C 退出")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
