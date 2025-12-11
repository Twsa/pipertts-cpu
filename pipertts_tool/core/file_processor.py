"""文件处理器"""

import logging
from pathlib import Path
from typing import Generator, Tuple, Optional, List, Dict
import shutil

from .tts_engine import TTSEngine
from ..config.settings import SUPPORTED_TEXT_EXTENSIONS, AUDIO_FORMAT

logger = logging.getLogger(__name__)


class FileProcessor:
    """文件处理器，负责处理单个文件和目录"""

    def __init__(self, tts_engine: TTSEngine):
        """
        初始化文件处理器

        Args:
            tts_engine: TTS引擎实例
        """
        self.tts_engine = tts_engine

    def process_single_file(self,
                           input_file: Path,
                           output_file: Path,
                           **kwargs) -> bool:
        """
        处理单个文件

        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径
            **kwargs: 传递给 TTS 引擎的参数

        Returns:
            bool: 成功返回 True，失败返回 False
        """
        if not input_file.exists():
            logger.error(f"输入文件不存在: {input_file}")
            return False

        if input_file.suffix.lower() not in SUPPORTED_TEXT_EXTENSIONS:
            logger.error(f"不支持的文件格式: {input_file.suffix}")
            return False

        # 确保输出文件有正确的扩展名
        if output_file.suffix.lower() != f".{AUDIO_FORMAT}":
            output_file = output_file.with_suffix(f".{AUDIO_FORMAT}")

        logger.info(f"处理文件: {input_file}")
        return self.tts_engine.synthesize(input_file, output_file, **kwargs)

    def process_directory(self,
                         input_dir: Path,
                         output_dir: Path,
                         recursive: bool = True,
                         **kwargs) -> Tuple[int, int]:
        """
        处理目录中的所有文本文件

        Args:
            input_dir: 输入目录路径
            output_dir: 输出目录路径
            recursive: 是否递归处理子目录
            **kwargs: 传递给 TTS 引擎的参数

        Returns:
            Tuple[int, int]: (成功处理的文件数, 总文件数)
        """
        if not input_dir.is_dir():
            logger.error(f"输入目录不存在: {input_dir}")
            return 0, 0

        # 获取所有文本文件
        files = list(self.find_text_files(input_dir, recursive))
        total_files = len(files)

        if total_files == 0:
            logger.warning(f"在目录 {input_dir} 中未找到支持的文本文件")
            return 0, 0

        logger.info(f"找到 {total_files} 个文本文件")

        success_count = 0
        for input_file in files:
            # 计算输出文件路径，保持目录结构
            relative_path = input_file.relative_to(input_dir)
            output_file = output_dir / relative_path.with_suffix(f".{AUDIO_FORMAT}")

            # 确保输出目录存在
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # 处理文件
            if self.process_single_file(input_file, output_file, **kwargs):
                success_count += 1

        logger.info(f"处理完成: {success_count}/{total_files} 个文件成功")
        return success_count, total_files

    def find_text_files(self,
                       directory: Path,
                       recursive: bool = True) -> Generator[Path, None, None]:
        """
        查找目录中的所有文本文件

        Args:
            directory: 目录路径
            recursive: 是否递归查找

        Yields:
            Path: 文本文件路径
        """
        if not directory.is_dir():
            return

        pattern = "**/*" if recursive else "*"
        for item in directory.glob(pattern):
            if item.is_file() and item.suffix.lower() in SUPPORTED_TEXT_EXTENSIONS:
                yield item

    def get_file_list(self,
                     input_path: Path,
                     recursive: bool = True) -> List[Path]:
        """
        获取要处理的文件列表

        Args:
            input_path: 输入路径（文件或目录）
            recursive: 如果是目录，是否递归

        Returns:
            List[Path]: 文件路径列表
        """
        if input_path.is_file():
            return [input_path]
        elif input_path.is_dir():
            return list(self.find_text_files(input_path, recursive))
        else:
            logger.error(f"路径不存在: {input_path}")
            return []

    def get_output_path(self,
                       input_path: Path,
                       output_path: Optional[Path] = None,
                       recursive: bool = True) -> Optional[Path]:
        """
        获取输出路径

        Args:
            input_path: 输入路径
            output_path: 输出路径（可选）
            recursive: 是否递归处理

        Returns:
            Optional[Path]: 输出路径
        """
        if input_path.is_file():
            # 单文件情况
            if output_path:
                # 如果输出路径是目录，则在目录中创建同名文件
                if output_path.is_dir() or (not output_path.exists() and output_path.suffix == ""):
                    return output_path / input_path.with_suffix(f".{AUDIO_FORMAT}").name
                else:
                    # 如果是文件，直接使用
                    return output_path.with_suffix(f".{AUDIO_FORMAT}")
            else:
                # 没有指定输出路径，在输入文件同目录创建
                return input_path.with_suffix(f".{AUDIO_FORMAT}")
        elif input_path.is_dir():
            # 目录情况
            if output_path:
                return output_path
            else:
                # 默认使用输入目录作为输出目录
                return input_path
        else:
            logger.error(f"输入路径不存在: {input_path}")
            return None