"""悬浮窗视觉演示。

用法: py demo_overlay.py
右键 → Skin 切换 Default / HypeRate。
右键 → Display Mode 切换 Classic / Data Panel / Minimal。
按 Ctrl+C 退出。
"""

import sys
import random

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from pulseglass.ui.overlay import OverlayWindow
from pulseglass.ui.themes import DisplayMode, get_skin


def main():
    app = QApplication(sys.argv)

    window = OverlayWindow()
    window.set_skin(get_skin("default"))
    window.set_display_mode(DisplayMode.CLASSIC)
    window.move(100, 100)
    window.show()

    bpm = 60

    def tick():
        nonlocal bpm
        delta = random.choice([-10, -6, -3, 0, 3, 6, 10, 15, 25])
        bpm = max(50, min(190, bpm + delta))
        window.update_bpm(bpm)

    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(1000)

    print("PulseGlass V2.0 — Default skin loaded")
    print("Right-click overlay → Skin to switch between Default / HypeRate")
    print("Right-click overlay → Display Mode to switch Classic / Data Panel / Minimal")
    print("Press Ctrl+C to exit")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
