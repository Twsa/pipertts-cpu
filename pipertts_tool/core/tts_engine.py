"""Piper-TTS 引擎封装"""

import subprocess
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Union

from ..config.settings import PIPER_EXECUTABLE

logger = logging.getLogger(__name__)


class TTSEngine:
    """Piper-TTS 引擎封装类"""

    def __init__(self, model_path: Optional[Path] = None, config_path: Optional[Path] = None):
        """
        初始化 TTS 引擎

        Args:
            model_path: ONNX 模型文件路径
            config_path: 模型配置文件路径
        """
        self.piper_path = self._find_piper_executable()
        self.model_path = model_path
        self.config_path = config_path

        if not self.piper_path:
            raise RuntimeError("未找到 Piper 可执行文件")

    def _find_piper_executable(self) -> Optional[Path]:
        """查找 Piper 可执行文件"""
        # 首先使用配置中的路径
        if PIPER_EXECUTABLE.exists():
            return PIPER_EXECUTABLE

        # 然后在 PATH 中查找
        try:
            result = subprocess.run(["which", "piper"], capture_output=True, text=True)
            if result.returncode == 0:
                return Path(result.stdout.strip())
        except:
            pass

        return None

    def synthesize(self,
                   input_file: Path,
                   output_file: Path,
                   speaker: Optional[int] = None,
                   length_scale: Optional[float] = None,
                   noise_scale: Optional[float] = None,
                   noise_w_scale: Optional[float] = None,
                   sentence_silence: Optional[float] = None,
                   volume: Optional[float] = None) -> bool:
        """
        合成单个文本文件为语音

        Args:
            input_file: 输入文本文件路径
            output_file: 输出音频文件路径
            speaker: 说话人ID
            length_scale: 语音长度缩放
            noise_scale: 噪声缩放
            noise_w_scale: 噪声宽度缩放
            sentence_silence: 句间静默时间
            volume: 音量

        Returns:
            bool: 成功返回 True，失败返回 False
        """
        if not self.model_path or not self.config_path:
            logger.error("模型路径或配置路径未设置")
            return False

        # 确保输出目录存在
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 构建 piper 命令
        cmd = [
            str(self.piper_path),
            "--model", str(self.model_path),
            "--config", str(self.config_path),
            "--input_file", str(input_file),
            "--output_file", str(output_file),
        ]

        # 注意：不添加 --cuda 参数，强制使用 CPU

        if speaker is not None:
            cmd.extend(["--speaker", str(speaker)])

        if length_scale is not None:
            cmd.extend(["--length_scale", str(length_scale)])

        if noise_scale is not None:
            cmd.extend(["--noise_scale", str(noise_scale)])

        if noise_w_scale is not None:
            cmd.extend(["--noise_w_scale", str(noise_w_scale)])

        if sentence_silence is not None:
            cmd.extend(["--sentence_silence", str(sentence_silence)])

        if volume is not None:
            cmd.extend(["--volume", str(volume)])

        try:
            logger.debug(f"执行命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            logger.info(f"成功转换: {input_file} -> {output_file}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"转换失败 {input_file}: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"转换出错 {input_file}: {str(e)}")
            return False