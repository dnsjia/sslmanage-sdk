"""
日志实现

提供日志记录的具体实现。
"""

import logging
import sys
from typing import Optional, Dict, Any
from pathlib import Path

from ..interfaces import ILogger, LogLevel


class Logger(ILogger):
    """日志记录实现类"""
    
    def __init__(
        self,
        name: str = "sslmanage",
        level: LogLevel = LogLevel.INFO,
        format_string: Optional[str] = None,
        log_file: Optional[str] = None
    ):
        """
        初始化日志记录器
        
        Args:
            name: 日志记录器名称
            level: 日志级别
            format_string: 日志格式
            log_file: 日志文件路径
        """
        self._logger = logging.getLogger(name)
        self._logger.setLevel(self._convert_level(level))
        
        # 清除现有处理器
        self._logger.handlers.clear()
        
        # 设置格式
        if format_string is None:
            format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        
        formatter = logging.Formatter(format_string)
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)
        
        # 文件处理器
        if log_file:
            self._add_file_handler(log_file, formatter)
    
    def _convert_level(self, level: LogLevel) -> int:
        """转换日志级别"""
        level_mapping = {
            LogLevel.DEBUG: logging.DEBUG,
            LogLevel.INFO: logging.INFO,
            LogLevel.WARNING: logging.WARNING,
            LogLevel.ERROR: logging.ERROR,
            LogLevel.CRITICAL: logging.CRITICAL,
        }
        return level_mapping.get(level, logging.INFO)
    
    def _add_file_handler(self, log_file: str, formatter: logging.Formatter) -> None:
        """添加文件处理器"""
        try:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)
        except Exception as e:
            self._logger.warning(f"无法创建日志文件处理器: {e}")
    
    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录调试信息"""
        self._logger.debug(message, extra=extra)
    
    def info(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录信息"""
        self._logger.info(message, extra=extra)
    
    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录警告"""
        self._logger.warning(message, extra=extra)
    
    def error(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录错误"""
        self._logger.error(message, extra=extra)
    
    def critical(self, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录严重错误"""
        self._logger.critical(message, extra=extra)
    
    def log(self, level: LogLevel, message: str, extra: Optional[Dict[str, Any]] = None) -> None:
        """记录日志"""
        log_level = self._convert_level(level)
        self._logger.log(log_level, message, extra=extra)
    
    def set_level(self, level: LogLevel) -> None:
        """设置日志级别"""
        self._logger.setLevel(self._convert_level(level))
    
    def add_handler(self, handler: Any) -> None:
        """添加日志处理器"""
        if isinstance(handler, logging.Handler):
            self._logger.addHandler(handler)
        else:
            raise TypeError("处理器必须是 logging.Handler 的实例")
    
    def get_logger(self) -> logging.Logger:
        """获取底层日志记录器"""
        return self._logger