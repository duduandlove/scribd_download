#!/usr/bin/env python3
"""
启动 Scribd 下载器桌面应用
"""

import sys
import os

# 确保当前目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import customtkinter
except ImportError:
    print("正在安装依赖...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter"])

from app import main

if __name__ == "__main__":
    main()
