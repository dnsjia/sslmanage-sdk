"""
HTTP请求头管理工具

提供统一的请求头管理功能，支持：
- 全局默认请求头配置
- Token自动注入
- 自定义请求头合并
- 线程安全的请求头管理
"""

import threading
from typing import Optional, Dict, Any, Union
from copy import deepcopy


class HeaderManager:
    """
    HTTP请求头管理器

    提供线程安全的请求头管理功能，支持：
    - 全局默认请求头
    - Token自动管理
    - 请求头优先级合并
    - 动态请求头生成
    """

    def __init__(self, default_headers: Optional[Dict[str, str]] = None):
        """
        初始化请求头管理器

        Args:
            default_headers: 默认请求头字典
        """
        self._lock = threading.RLock()
        self._default_headers = default_headers or {}
        self._global_headers = {}
        self._token = None
        self._user_agent = "sslmanage-python-sdk"

    def set_default_headers(self, headers: Dict[str, str]) -> None:
        """
        设置默认请求头

        Args:
            headers: 默认请求头字典
        """
        with self._lock:
            self._default_headers = deepcopy(headers)

    def update_default_headers(self, headers: Dict[str, str]) -> None:
        """
        更新默认请求头

        Args:
            headers: 要更新的请求头字典
        """
        with self._lock:
            self._default_headers.update(headers)

    def set_global_headers(self, headers: Dict[str, str]) -> None:
        """
        设置全局请求头（会应用到所有请求）

        Args:
            headers: 全局请求头字典
        """
        with self._lock:
            self._global_headers = deepcopy(headers)

    def update_global_headers(self, headers: Dict[str, str]) -> None:
        """
        更新全局请求头

        Args:
            headers: 要更新的请求头字典
        """
        with self._lock:
            self._global_headers.update(headers)

    def set_token(self, token: Optional[str]) -> None:
        """
        设置认证Token

        Args:
            token: JWT Token字符串
        """
        with self._lock:
            self._token = token

    def clear_token(self) -> None:
        """清除认证Token"""
        with self._lock:
            self._token = None

    def set_user_agent(self, user_agent: str) -> None:
        """
        设置User-Agent

        Args:
            user_agent: User-Agent字符串
        """
        with self._lock:
            self._user_agent = user_agent

    def get_headers(self, 
                   additional_headers: Optional[Dict[str, str]] = None,
                   include_auth: bool = True,
                   include_content_type: bool = True) -> Dict[str, str]:
        """
        获取合并后的请求头

        请求头优先级（从低到高）：
        1. 默认请求头
        2. 全局请求头
        3. 自动生成的请求头（Token, User-Agent, Content-Type）
        4. 临时请求头（additional_headers）

        Args:
            additional_headers: 临时请求头
            include_auth: 是否包含认证头
            include_content_type: 是否包含Content-Type头

        Returns:
            Dict[str, str]: 合并后的请求头
        """
        with self._lock:
            # 1. 从默认请求头开始
            headers = deepcopy(self._default_headers)

            # 2. 合并全局请求头
            headers.update(self._global_headers)

            # 3. 添加自动生成的请求头
            if include_content_type and "Content-Type" not in headers:
                headers["Content-Type"] = "application/json"

            if "User-Agent" not in headers:
                headers["User-Agent"] = self._user_agent

            if include_auth and self._token and "token" not in headers:
                headers["token"] = f"jwt {self._token}"

            # 4. 合并临时请求头（优先级最高）
            if additional_headers:
                headers.update(additional_headers)

            return headers

    def get_auth_headers(self, 
                        additional_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """
        获取包含认证信息的请求头

        Args:
            additional_headers: 临时请求头

        Returns:
            Dict[str, str]: 包含认证信息的请求头
        """
        return self.get_headers(additional_headers, include_auth=True)

    def get_basic_headers(self, 
                         additional_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """
        获取基础请求头（不包含认证信息）

        Args:
            additional_headers: 临时请求头

        Returns:
            Dict[str, str]: 基础请求头
        """
        return self.get_headers(additional_headers, include_auth=False)

    def remove_header(self, key: str) -> None:
        """
        从全局请求头中移除指定的键

        Args:
            key: 要移除的请求头键
        """
        with self._lock:
            self._global_headers.pop(key, None)
            self._default_headers.pop(key, None)

    def has_token(self) -> bool:
        """
        检查是否设置了Token

        Returns:
            bool: 是否有Token
        """
        with self._lock:
            return self._token is not None

    def get_token(self) -> Optional[str]:
        """
        获取当前Token

        Returns:
            Optional[str]: 当前Token或None
        """
        with self._lock:
            return self._token

    def get_headers_info(self) -> Dict[str, Any]:
        """
        获取请求头管理器的状态信息（调试用）

        Returns:
            Dict[str, Any]: 状态信息
        """
        with self._lock:
            return {
                "has_token": self._token is not None,
                "token_length": len(self._token) if self._token else 0,
                "user_agent": self._user_agent,
                "default_headers_count": len(self._default_headers),
                "global_headers_count": len(self._global_headers),
                "default_headers": list(self._default_headers.keys()),
                "global_headers": list(self._global_headers.keys())
            }

    def reset(self) -> None:
        """重置所有请求头配置"""
        with self._lock:
            self._default_headers.clear()
            self._global_headers.clear()
            self._token = None
            self._user_agent = "sslmanage-python-sdk"

    def create_request_context(self, 
                              headers: Optional[Dict[str, str]] = None,
                              **kwargs) -> 'RequestContext':
        """
        创建请求上下文，用于临时修改请求头

        Args:
            headers: 临时请求头
            **kwargs: 其他上下文参数

        Returns:
            RequestContext: 请求上下文对象
        """
        return RequestContext(self, headers, **kwargs)


class RequestContext:
    """
    请求上下文管理器

    用于在特定范围内临时修改请求头配置
    """

    def __init__(self, 
                 header_manager: HeaderManager,
                 temp_headers: Optional[Dict[str, str]] = None,
                 temp_token: Optional[str] = None,
                 temp_user_agent: Optional[str] = None):
        """
        初始化请求上下文

        Args:
            header_manager: 请求头管理器实例
            temp_headers: 临时请求头
            temp_token: 临时Token
            temp_user_agent: 临时User-Agent
        """
        self.header_manager = header_manager
        self.temp_headers = temp_headers
        self.temp_token = temp_token
        self.temp_user_agent = temp_user_agent
        
        # 保存原始状态
        self.original_token = None
        self.original_user_agent = None
        self.original_global_headers = None

    def __enter__(self) -> 'RequestContext':
        """进入上下文"""
        with self.header_manager._lock:
            # 保存原始状态
            self.original_token = self.header_manager._token
            self.original_user_agent = self.header_manager._user_agent
            self.original_global_headers = deepcopy(self.header_manager._global_headers)

            # 应用临时配置
            if self.temp_token is not None:
                self.header_manager._token = self.temp_token
            
            if self.temp_user_agent is not None:
                self.header_manager._user_agent = self.temp_user_agent
            
            if self.temp_headers:
                self.header_manager._global_headers.update(self.temp_headers)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文，恢复原始状态"""
        with self.header_manager._lock:
            self.header_manager._token = self.original_token
            self.header_manager._user_agent = self.original_user_agent
            self.header_manager._global_headers = self.original_global_headers

    def get_headers(self, 
                   additional_headers: Optional[Dict[str, str]] = None,
                   **kwargs) -> Dict[str, str]:
        """
        在当前上下文中获取请求头

        Args:
            additional_headers: 额外的请求头
            **kwargs: 其他参数

        Returns:
            Dict[str, str]: 合并后的请求头
        """
        return self.header_manager.get_headers(additional_headers, **kwargs)


# 默认的全局请求头管理器实例
default_header_manager = HeaderManager({
    "Content-Type": "application/json",
    "User-Agent": "sslmanage-python-sdk"
})