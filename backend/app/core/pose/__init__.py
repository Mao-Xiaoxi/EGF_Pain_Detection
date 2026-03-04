"""
基于YOLO26的姿态估计模块
"""

from .pose_detector import PoseDetector

# 版本信息
__version__ = "1.0.0"
__author__ = "Zhang Hao"

# 控制 from core import * 时导出的内容
__all__ = ['PoseDetector']