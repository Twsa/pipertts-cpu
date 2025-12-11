"""进度显示工具"""

import logging
from typing import Optional, Iterable
from tqdm import tqdm

logger = logging.getLogger(__name__)


class ProgressBar:
    """进度条封装类"""

    def __init__(self,
                 total: Optional[int] = None,
                 description: str = "处理中",
                 unit: str = "it",
                 disable: bool = False):
        """
        初始化进度条

        Args:
            total: 总数
            description: 描述
            unit: 单位
            disable: 是否禁用进度条
        """
        self.pbar = tqdm(
            total=total,
            desc=description,
            unit=unit,
            disable=disable or not self._should_show_progress()
        )
        self.closed = False

    def _should_show_progress(self) -> bool:
        """判断是否应该显示进度条"""
        # 如果日志级别是 DEBUG 或更高，显示详细进度
        return logger.level <= logging.INFO

    def update(self, n: int = 1, description: Optional[str] = None):
        """
        更新进度

        Args:
            n: 增量
            description: 新的描述（可选）
        """
        if self.closed:
            return

        self.pbar.update(n)
        if description:
            self.pbar.set_description(description)

    def set_description(self, description: str):
        """设置描述"""
        if not self.closed:
            self.pbar.set_description(description)

    def set_postfix(self, **kwargs):
        """设置后缀信息"""
        if not self.closed:
            self.pbar.set_postfix(**kwargs)

    def close(self):
        """关闭进度条"""
        if not self.closed:
            self.pbar.close()
            self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class FileProgress(ProgressBar):
    """文件处理进度条"""

    def __init__(self, files: Iterable, description: str = "处理文件"):
        """
        初始化文件进度条

        Args:
            files: 文件列表
            description: 描述
        """
        # 计算文件总数
        total = len(files) if hasattr(files, '__len__') else None
        super().__init__(total=total, description=description, unit="files")


class DownloadProgress(ProgressBar):
    """下载进度条"""

    def __init__(self, description: str = "下载中"):
        """
        初始化下载进度条

        Args:
            description: 描述
        """
        super().__init__(description=description, unit="B", unit_scale=True)