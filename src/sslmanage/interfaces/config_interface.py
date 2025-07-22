"""
配置管理接口定义

定义配置管理相关的接口抽象，支持不同的配置来源。
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Union


class IConfiguration(ABC):
    """配置管理接口"""
    
    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
        """
        pass
    
    @abstractmethod
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取配置段
        
        Args:
            section: 配置段名称
            
        Returns:
            Dict[str, Any]: 配置段内容
        """
        pass
    
    @abstractmethod
    def has(self, key: str) -> bool:
        """
        检查配置键是否存在
        
        Args:
            key: 配置键
            
        Returns:
            bool: 是否存在
        """
        pass
    
    @abstractmethod
    def load_from_file(self, file_path: str) -> None:
        """
        从文件加载配置
        
        Args:
            file_path: 配置文件路径
        """
        pass
    
    @abstractmethod
    def load_from_env(self, prefix: str = "") -> None:
        """
        从环境变量加载配置
        
        Args:
            prefix: 环境变量前缀
        """
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """
        验证配置
        
        Returns:
            bool: 配置是否有效
        """
        pass