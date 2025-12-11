"""字幕生成器 - 使用 whisper-lrc 生成 LRC 格式字幕"""

import logging
import subprocess
from pathlib import Path
from typing import Optional, List

logger = logging.getLogger(__name__)


class SubtitleGenerator:
    """字幕生成器，使用 whisper-lrc 生成 LRC 格式字幕"""

    def __init__(self, whisper_lrc_path: Optional[str] = None):
        """
        初始化字幕生成器

        Args:
            whisper_lrc_path: whisper-lrc 命令路径，如果为 None 则在 PATH 中查找
        """
        self.whisper_lrc_path = whisper_lrc_path or self._find_whisper_lrc()

        if not self.whisper_lrc_path:
            logger.warning("未找到 whisper-lrc 命令，请确保已安装 whisper-lrc")

    def _find_whisper_lrc(self) -> Optional[str]:
        """在 PATH 中查找 whisper-lrc 命令"""
        try:
            result = subprocess.run(["which", "whisper-lrc"], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        return None

    def generate_subtitle(self,
                         audio_file: Path,
                         output_file: Optional[Path] = None,
                         language: str = "en",
                         model: str = "base") -> Optional[Path]:
        """
        为音频文件生成字幕

        Args:
            audio_file: 音频文件路径
            output_file: 输出字幕文件路径，如果为 None 则使用音频文件名
            language: 语言代码（默认为英语）
            model: Whisper 模型大小（tiny, base, small, medium, large）

        Returns:
            Optional[Path]: 生成的字幕文件路径，失败返回 None
        """
        if not self.whisper_lrc_path:
            logger.error("whisper-lrc 未安装或不在 PATH 中")
            return None

        if not audio_file.exists():
            logger.error(f"音频文件不存在: {audio_file}")
            return None

        # 设置输出文件路径
        if output_file is None:
            output_file = audio_file.with_suffix('.lrc')
        else:
            output_file = output_file.with_suffix('.lrc')

        # 确保输出目录存在
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 构建命令
        cmd = [
            self.whisper_lrc_path,
            str(audio_file),
            "--language", language,
            "--model", model,
            "--output", str(output_file)
        ]

        try:
            logger.info(f"正在生成字幕: {audio_file}")
            logger.debug(f"执行命令: {' '.join(cmd)}")

            result = subprocess.run(cmd, capture_output=True, text=True, check=True)

            if output_file.exists():
                logger.info(f"字幕生成成功: {output_file}")
                return output_file
            else:
                logger.error("字幕文件未生成")
                return None

        except subprocess.CalledProcessError as e:
            logger.error(f"字幕生成失败: {e.stderr}")
            return None
        except Exception as e:
            logger.error(f"生成字幕时出错: {str(e)}")
            return None

    def generate_batch_subtitles(self,
                                 audio_files: List[Path],
                                 output_dir: Optional[Path] = None,
                                 language: str = "en",
                                 model: str = "base") -> List[Path]:
        """
        批量生成字幕

        Args:
            audio_files: 音频文件路径列表
            output_dir: 输出目录，如果为 None 则与音频文件同目录
            language: 语言代码
            model: Whisper 模型大小

        Returns:
            List[Path]: 成功生成的字幕文件路径列表
        """
        generated_subtitles = []

        for audio_file in audio_files:
            # 计算输出文件路径
            if output_dir:
                relative_path = audio_file.name
                output_file = output_dir / relative_path
            else:
                output_file = None

            # 生成字幕
            subtitle_file = self.generate_subtitle(
                audio_file,
                output_file,
                language=language,
                model=model
            )

            if subtitle_file:
                generated_subtitles.append(subtitle_file)

        logger.info(f"批量字幕生成完成: {len(generated_subtitles)}/{len(audio_files)} 个文件成功")
        return generated_subtitles

    def verify_whisper_lrc(self) -> bool:
        """
        验证 whisper-lrc 是否可用

        Returns:
            bool: 可用返回 True
        """
        if not self.whisper_lrc_path:
            return False

        try:
            result = subprocess.run(
                [self.whisper_lrc_path, "--help"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except:
            return False

    def get_available_models(self) -> List[str]:
        """
        获取可用的 Whisper 模型列表

        Returns:
            List[str]: 模型名称列表
        """
        # Whisper 支持的模型大小
        return ["tiny", "base", "small", "medium", "large"]