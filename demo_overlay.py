"""悬浮窗视觉演示：模拟心率波动，展示三区间动画效果。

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
    window.move(100, 100)
    window.show()

    bpm = 60

    def tick():
        nonlocal bpm
        delta = random.choice([-8, -5, -3, -1, 0, 1, 3, 5, 8, 12, 20])
        bpm = max(50, min(180, bpm + delta))
        window.update_bpm(bpm)

    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(1000)

    print("PulseGlass Animation Demo")
    print("Watch the overlay window:")
    print("  Zone 1 (BPM<90):   breathing glow")
    print("  Zone 2 (90-130):   heartbeat synced to BPM")
    print("  Zone 3 (BPM>130):  flashing + shaking")
    print("Press Ctrl+C to exit")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
