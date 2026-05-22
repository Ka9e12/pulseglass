"""Pytest 共享 fixtures。"""

import sys
import pytest
from PyQt5.QtWidgets import QApplication


@pytest.fixture(scope="session")
def qapp():
    """提供全局 QApplication 实例（整个测试会话共享）。"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app
