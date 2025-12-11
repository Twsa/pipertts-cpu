"""
Piper-TTS 文本转语音工具

一个基于 Piper-TTS 的文本转语音工具，支持单文件和递归目录转换。
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .core.tts_engine import TTSEngine
from .core.file_processor import FileProcessor
from .core.model_manager import ModelManager

__all__ = [
    "TTSEngine",
    "FileProcessor",
    "ModelManager",
]