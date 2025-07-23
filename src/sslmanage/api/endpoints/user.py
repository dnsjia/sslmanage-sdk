"""
用户相关API端点

实现用户信息获取、更新等功能。
"""

from typing import Optional
from ...models.user import UserInfo
from ...exceptions import APIException, AuthenticationError
from ...utils.http_client import HTTPClient
from ...utils.headers import HeaderManager
from ..base import BaseAPI


class UserAPI(BaseAPI):
    """用户API端点类"""

    def __init__(self, 
                 http_client: HTTPClient, 
                 base_url: str, 
                 api_version: str,
                 header_manager: Optional[HeaderManager] = None):
        """
        初始化用户API

        Args:
            http_client: HTTP客户端实例
            base_url: API基础URL
            api_version: API版本
            header_manager: 请求头管理器
        """
        super().__init__(http_client, base_url, api_version, header_manager)

    def get_user_info(self, token: str) -> UserInfo:
        """
        获取用户信息

        Args:
            token: 访问令牌

        Returns:
            UserInfo: 用户信息对象

        Raises:
            AuthenticationError: 认证失败
            APIException: API调用失败
        """
        if not token:
            raise AuthenticationError("Token不能为空")

        # 临时设置token
        original_token = self.get_token()
        self.set_token(token)

        try:
            # 使用基础类的get方法，自动处理认证头和错误
            data = self.get("/user/info")
            user_data = data.get("data", {})
            return UserInfo.from_dict(user_data)
        finally:
            # 恢复原始token
            self.set_token(original_token)
