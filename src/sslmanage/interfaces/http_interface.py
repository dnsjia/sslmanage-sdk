"""
HTTP客户端接口定义

定义HTTP请求相关的接口抽象，支持不同的HTTP实现。
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Union
from ..models.base import HTTPResponse


class IHTTPClient(ABC):
    """HTTP客户端接口"""
    
    @abstractmethod
    async def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Union[Dict[str, Any], str, bytes]] = None,
        json: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None,
        **kwargs
    ) -> HTTPResponse:
        """
        发送HTTP请求
        
        Args:
            method: HTTP方法
            url: 请求URL
            headers: 请求头
            params: URL参数
            data: 请求体数据
            json: JSON数据
            timeout: 超时时间
            **kwargs: 其他参数
            
        Returns:
            HTTPResponse: 响应对象
        """
        pass
    
    @abstractmethod
    async def get(self, url: str, **kwargs) -> HTTPResponse:
        """发送GET请求"""
        pass
    
    @abstractmethod
    async def post(self, url: str, **kwargs) -> HTTPResponse:
        """发送POST请求"""
        pass
    
    @abstractmethod
    async def put(self, url: str, **kwargs) -> HTTPResponse:
        """发送PUT请求"""
        pass
    
    @abstractmethod
    async def delete(self, url: str, **kwargs) -> HTTPResponse:
        """发送DELETE请求"""
        pass
    
    @abstractmethod
    def close(self) -> None:
        """关闭连接"""
        pass
    
    @abstractmethod
    def set_default_headers(self, headers: Dict[str, str]) -> None:
        """设置默认请求头"""
        pass
    
    @abstractmethod
    def set_auth_token(self, token: str) -> None:
        """设置认证令牌"""
        pass