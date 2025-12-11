"""配置设置"""

from pathlib import Path
import os

# 模型目录
MODEL_DIR = Path.home() / ".pipertts-tool" / "models"

# 可用的英文语音模型
VOICE_MODELS = {
    # Lessac (Male) - 默认使用
    "lessac": {
        "name": "Lessac (Male)",
        "description": "清晰的男声，适合各类内容",
        "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
    },
    # Lessac (Male) - 高质量
    "lessac_high": {
        "name": "Lessac High Quality (Male)",
        "description": "高质量男声，文件较大但效果更好",
        "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/high/en_US-lessac-high.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/high/en_US-lessac-high.onnx.json",
    },
    # Amy (Female)
    "amy": {
        "name": "Amy (Female)",
        "description": "自然的女声",
        "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/en_US-amy-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/amy/medium/en_US-amy-medium.onnx.json",
    },
    # Jessica (Female)
    "jessica": {
        "name": "Jessica (Female)",
        "description": "清晰的女声，适合播报",
        "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/jessica/medium/en_US-jessica-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/jessica/medium/en_US-jessica-medium.onnx.json",
    },
    # Lessac (Male) - 低质量
    "lessac_low": {
        "name": "Lessac Low Quality (Male)",
        "description": "低质量男声，文件小速度快",
        "model_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/low/en_US-lessac-low.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/low/en_US-lessac-low.onnx.json",
    },
}

# 默认模型信息
DEFAULT_VOICE = "lessac"
DEFAULT_MODEL = VOICE_MODELS[DEFAULT_VOICE]

# Piper 可执行文件路径
PIPER_EXECUTABLE = Path(os.environ.get("PIPER_PATH", "/home/vagrant/AI/pipertts-cpu/venv/bin/piper"))

# 支持的文本文件扩展名
SUPPORTED_TEXT_EXTENSIONS = {".txt"}

# 音频输出格式
AUDIO_FORMAT = "wav"

# 字幕格式
SUBTITLE_FORMAT = "lrc"