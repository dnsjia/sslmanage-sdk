"""
存储服务接口定义

定义令牌存储相关的接口抽象，支持不同的存储实现。
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from datetime import datetime


class ITokenStorage(ABC):
    """令牌存储接口"""
    
    @abstractmethod
    def store_token(
        self, 
        token: str, 
        expires_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        存储令牌
        
        Args:
            token: 访问令牌
            expires_at: 过期时间
            metadata: 元数据
        """
        pass
    
    @abstractmethod
    def get_token(self) -> Optional[str]:
        """
        获取令牌
        
        Returns:
            Optional[str]: 访问令牌
        """
        pass
    
    @abstractmethod
    def remove_token(self) -> None:
        """移除令牌"""
        pass
    
    @abstractmethod
    def is_token_valid(self) -> bool:
        """
        检查令牌是否有效
        
        Returns:
            bool: 是否有效
        """
        pass
    
    @abstractmethod
    def get_token_metadata(self) -> Optional[Dict[str, Any]]:
        """
        获取令牌元数据
        
        Returns:
            Optional[Dict[str, Any]]: 元数据
        """
        pass
    
    @abstractmethod
    def store_refresh_token(self, refresh_token: str) -> None:
        """
        存储刷新令牌
        
        Args:
            refresh_token: 刷新令牌
        """
        pass
    
    @abstractmethod
    def get_refresh_token(self) -> Optional[str]:
        """
        获取刷新令牌
        
        Returns:
            Optional[str]: 刷新令牌
        """
        pass