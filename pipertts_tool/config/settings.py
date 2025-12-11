"""配置设置"""

from pathlib import Path
import os

# 模型目录
MODEL_DIR = Path.home() / ".pipertts-tool" / "models"

# 默认模型信息
DEFAULT_MODEL = {
    "name": "lessac_medium",
    "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
    "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
}

# Piper 可执行文件路径
PIPER_EXECUTABLE = Path(os.environ.get("PIPER_PATH", "/home/vagrant/AI/pipertts-cpu/venv/bin/piper"))

# 支持的文本文件扩展名
SUPPORTED_TEXT_EXTENSIONS = {".txt"}

# 音频输出格式
AUDIO_FORMAT = "wav"

# 字幕格式
SUBTITLE_FORMAT = "lrc"