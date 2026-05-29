"""工具函数模块：路径解析、文件校验、日志辅助。"""

import logging
import sys
from pathlib import Path
from typing import Union

PathLike = Union[str, Path]


def resolve_path(path: PathLike) -> Path:
    """将字符串或 Path 统一转为 pathlib.Path 对象。"""
    return Path(path).resolve()


def validate_file(path: PathLike, purpose: str = "") -> Path:
    """校验文件存在，返回绝对路径。不存在时抛出 FileNotFoundError。"""
    path_obj = resolve_path(path)
    if not path_obj.exists():
        msg = f"文件不存在: {path_obj}"
        if purpose:
            msg += f" （用途: {purpose}）"
        raise FileNotFoundError(msg)
    if not path_obj.is_file():
        raise FileNotFoundError(f"路径不是文件: {path_obj}")
    return path_obj


def setup_logger(name: str = "sign_lang", level: int = logging.INFO) -> logging.Logger:
    """配置并返回命名 logger，输出到 stdout。"""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s - %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
