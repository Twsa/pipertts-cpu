"""模型管理器"""

import logging
import requests
import hashlib
from pathlib import Path
from typing import Optional, Tuple, Dict
import json

from ..config.settings import MODEL_DIR, DEFAULT_MODEL, VOICE_MODELS, DEFAULT_VOICE

logger = logging.getLogger(__name__)


class ModelManager:
    """模型管理器，负责下载和管理 Piper-TTS 模型"""

    def __init__(self, model_dir: Optional[Path] = None):
        """
        初始化模型管理器

        Args:
            model_dir: 模型存储目录，默认为 ~/.pipertts-tool/models
        """
        self.model_dir = model_dir or MODEL_DIR
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def download_model(self,
                      model_url: str,
                      config_url: str,
                      force: bool = False) -> Tuple[Optional[Path], Optional[Path]]:
        """
        下载模型文件

        Args:
            model_url: 模型文件 URL
            config_url: 配置文件 URL
            force: 是否强制重新下载

        Returns:
            Tuple[Optional[Path], Optional[Path]]: (模型文件路径, 配置文件路径)
        """
        model_name = Path(model_url).name
        config_name = Path(config_url).name

        model_path = self.model_dir / model_name
        config_path = self.model_dir / config_name

        # 检查文件是否已存在
        if not force and model_path.exists() and config_path.exists():
            logger.info(f"模型已存在: {model_path}")
            return model_path, config_path

        logger.info(f"开始下载模型...")
        logger.info(f"模型文件: {model_url}")
        logger.info(f"配置文件: {config_url}")

        # 下载模型文件
        if not self._download_file(model_url, model_path, force):
            return None, None

        # 下载配置文件
        if not self._download_file(config_url, config_path, force):
            return None, None

        logger.info(f"模型下载完成: {self.model_dir}")
        return model_path, config_path

    def download_voice_model(self, voice_name: str, force: bool = False) -> Tuple[Optional[Path], Optional[Path]]:
        """
        下载指定音色的模型

        Args:
            voice_name: 音色名称
            force: 是否强制重新下载

        Returns:
            Tuple[Optional[Path], Optional[Path]]: (模型文件路径, 配置文件路径)
        """
        if voice_name not in VOICE_MODELS:
            logger.error(f"不支持的音色: {voice_name}")
            logger.info(f"可用音色: {', '.join(VOICE_MODELS.keys())}")
            return None, None

        voice_info = VOICE_MODELS[voice_name]
        return self.download_model(
            voice_info["model_url"],
            voice_info["config_url"],
            force
        )

    def download_default_model(self, force: bool = False) -> Tuple[Optional[Path], Optional[Path]]:
        """
        下载默认模型

        Args:
            force: 是否强制重新下载

        Returns:
            Tuple[Optional[Path], Optional[Path]]: (模型文件路径, 配置文件路径)
        """
        return self.download_voice_model(DEFAULT_VOICE, force)

    def _download_file(self, url: str, output_path: Path, force: bool = False) -> bool:
        """
        下载单个文件

        Args:
            url: 下载 URL
            output_path: 输出文件路径
            force: 是否强制重新下载

        Returns:
            bool: 成功返回 True
        """
        if output_path.exists() and not force:
            logger.debug(f"文件已存在，跳过下载: {output_path}")
            return True

        try:
            logger.info(f"下载中: {url}")
            response = requests.get(url, stream=True)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            logger.debug(f"下载进度: {progress:.1f}%")

            logger.info(f"下载完成: {output_path}")
            return True

        except Exception as e:
            logger.error(f"下载失败 {url}: {str(e)}")
            # 删除部分下载的文件
            if output_path.exists():
                output_path.unlink()
            return False

    def verify_model(self, model_path: Path, config_path: Path) -> bool:
        """
        验证模型文件的完整性

        Args:
            model_path: 模型文件路径
            config_path: 配置文件路径

        Returns:
            bool: 验证通过返回 True
        """
        # 检查文件是否存在
        if not model_path.exists():
            logger.error(f"模型文件不存在: {model_path}")
            return False

        if not config_path.exists():
            logger.error(f"配置文件不存在: {config_path}")
            return False

        # 检查文件大小
        if model_path.stat().st_size == 0:
            logger.error(f"模型文件为空: {model_path}")
            return False

        if config_path.stat().st_size == 0:
            logger.error(f"配置文件为空: {config_path}")
            return False

        # 验证配置文件是否是有效的 JSON
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"配置文件格式错误: {e}")
            return False

        logger.info("模型验证通过")
        return True

    def list_models(self) -> Dict[str, Tuple[Path, Path]]:
        """
        列出所有已下载的模型

        Returns:
            Dict[str, Tuple[Path, Path]]: 模型名称到(模型文件, 配置文件)的映射
        """
        models = {}

        # 查找所有 .onnx 文件
        for model_file in self.model_dir.glob("*.onnx"):
            model_name = model_file.stem
            config_file = self.model_dir / f"{model_name}.json"

            if config_file.exists():
                # 使用文件名作为键
                models[model_name] = (model_file, config_file)

        return models

    def get_voice_model_paths(self, voice_name: str) -> Tuple[Optional[Path], Optional[Path]]:
        """
        获取指定音色的模型路径

        Args:
            voice_name: 音色名称

        Returns:
            Tuple[Optional[Path], Optional[Path]]: (模型文件路径, 配置文件路径)
        """
        if voice_name not in VOICE_MODELS:
            return None, None

        # 根据音色名称推断文件名
        voice_info = VOICE_MODELS[voice_name]
        model_name = Path(voice_info["model_url"]).name
        config_name = Path(voice_info["config_url"]).name

        model_path = self.model_dir / model_name
        config_path = self.model_dir / config_name

        if model_path.exists() and config_path.exists():
            return model_path, config_path

        return None, None

    def get_default_model_paths(self) -> Tuple[Optional[Path], Optional[Path]]:
        """
        获取默认模型的路径

        Returns:
            Tuple[Optional[Path], Optional[Path]]: (模型文件路径, 配置文件路径)
        """
        return self.get_voice_model_paths(DEFAULT_VOICE)