"""
异步HTTP客户端实现

提供异步HTTP请求处理功能。
"""

import asyncio
import json
from typing import Optional, Dict, Any, Union
import aiohttp
from aiohttp import ClientTimeout, ClientSession

from ..interfaces import IHTTPClient
from ..models.base import HTTPResponse
from ..exceptions import NetworkError


class AsyncHTTPClient(IHTTPClient):
    """异步HTTP客户端实现"""
    
    def __init__(
        self,
        timeout: int = 10,
        max_retries: int = 3,
        session: Optional[ClientSession] = None
    ):
        """
        初始化HTTP客户端
        
        Args:
            timeout: 请求超时时间
            max_retries: 最大重试次数
            session: 可选的aiohttp会话
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self._session = session
        self._default_headers: Dict[str, str] = {}
        self._closed = False
    
    async def _get_session(self) -> ClientSession:
        """获取HTTP会话"""
        if self._session is None or self._session.closed:
            timeout = ClientTimeout(total=self.timeout)
            self._session = ClientSession(
                timeout=timeout,
                headers=self._default_headers
            )
        return self._session
    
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
        """发送HTTP请求"""
        if self._closed:
            raise NetworkError("HTTP客户端已关闭")
        
        session = await self._get_session()
        request_timeout = timeout or self.timeout
        
        # 合并请求头
        merged_headers = self._default_headers.copy()
        if headers:
            merged_headers.update(headers)
        
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                timeout_obj = ClientTimeout(total=request_timeout)
                
                async with session.request(
                    method=method.upper(),
                    url=url,
                    headers=merged_headers,
                    params=params,
                    data=data,
                    json=json,
                    timeout=timeout_obj,
                    **kwargs
                ) as response:
                    content = await response.read()
                    text = await response.text()
                    
                    return HTTPResponse(
                        status_code=response.status,
                        headers=dict(response.headers),
                        content=content,
                        text=text,
                        encoding=response.get_encoding(),
                        url=str(response.url)
                    )
                    
            except asyncio.TimeoutError as e:
                last_exception = NetworkError(f"请求超时: {e}", error_code="TIMEOUT")
            except aiohttp.ClientError as e:
                last_exception = NetworkError(f"请求失败: {e}", error_code="CLIENT_ERROR")
            except Exception as e:
                last_exception = NetworkError(f"未知错误: {e}", error_code="UNKNOWN_ERROR")
            
            # 如果不是最后一次尝试，等待后重试
            if attempt < self.max_retries:
                await asyncio.sleep(0.5 * (attempt + 1))  # 指数退避
        
        # 所有重试都失败了
        raise last_exception
    
    async def get(self, url: str, **kwargs) -> HTTPResponse:
        """发送GET请求"""
        return await self.request("GET", url, **kwargs)
    
    async def post(self, url: str, **kwargs) -> HTTPResponse:
        """发送POST请求"""
        return await self.request("POST", url, **kwargs)
    
    async def put(self, url: str, **kwargs) -> HTTPResponse:
        """发送PUT请求"""
        return await self.request("PUT", url, **kwargs)
    
    async def delete(self, url: str, **kwargs) -> HTTPResponse:
        """发送DELETE请求"""
        return await self.request("DELETE", url, **kwargs)
    
    def close(self) -> None:
        """关闭HTTP客户端"""
        if self._session and not self._session.closed:
            # 在同步上下文中关闭异步会话
            if asyncio.get_event_loop().is_running():
                # 如果事件循环正在运行，创建任务
                asyncio.create_task(self._session.close())
            else:
                # 如果事件循环没有运行，直接运行
                asyncio.run(self._session.close())
        
        self._closed = True
    
    def set_default_headers(self, headers: Dict[str, str]) -> None:
        """设置默认请求头"""
        self._default_headers.update(headers)
    
    def set_auth_token(self, token: str) -> None:
        """设置认证令牌"""
        self._default_headers["Authorization"] = f"Bearer {token}"
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        self.close()