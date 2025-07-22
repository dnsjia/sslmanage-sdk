"""
认证服务接口定义

定义认证相关的接口抽象，支持不同的认证实现方式。
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from ..models.auth import UserLoginResponse
from ..models.user import UserInfo


class IAuthService(ABC):
    """认证服务接口"""
    
    @abstractmethod
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
            **kwargs: 扩展参数
            
        Returns:
            UserLoginResponse: 登录响应
        """
        pass
    
    @abstractmethod
    async def logout(self, token: Optional[str] = None) -> UserLoginResponse:
        """
        用户登出
        
        Args:
            token: 访问令牌
            
        Returns:
            UserLoginResponse: 登出响应
        """
        pass
    
    @abstractmethod
    async def refresh_token(self, refresh_token: str) -> UserLoginResponse:
        """
        刷新访问令牌
        
        Args:
            refresh_token: 刷新令牌
            
        Returns:
            UserLoginResponse: 刷新响应
        """
        pass
    
    @abstractmethod
    async def get_user_info(self, token: str) -> UserInfo:
        """
        获取用户信息
        
        Args:
            token: 访问令牌
            
        Returns:
            UserInfo: 用户信息
        """
        pass
    
    @abstractmethod
    def validate_token(self, token: str) -> bool:
        """
        验证令牌有效性
        
        Args:
            token: 访问令牌
            
        Returns:
            bool: 是否有效
        """
        pass