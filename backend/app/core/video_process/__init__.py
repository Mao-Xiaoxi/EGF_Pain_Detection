
"""
视频帧的处理模块，为视频模态的推理提供集成的处理数据
"""
from .video_process import VideoProcessor

# 版本信息
__version__ = "1.0.0"
__author__ = "Zhang Hao"

# 控制 from core import * 时导出的内容
__all__ = ['PoseDetector']