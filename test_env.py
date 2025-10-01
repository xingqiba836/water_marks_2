#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单的测试脚本，用于验证环境配置是否正确
"""

import os
import sys
from PIL import Image
import tkinter as tk

print("=== 环境测试 ===")
print(f"Python版本: {sys.version}")
print(f"PIL版本: {Image.__version__}")
print(f"Tkinter版本: {tk.TkVersion}")
print("\n环境测试通过！您可以运行 main.py 启动应用。")