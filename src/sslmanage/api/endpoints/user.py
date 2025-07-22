"""
用户相关API端点

实现用户信息获取、更新等功能。
"""

from typing import Dict, Any
from src.sslmanage.models import UserInfo
from src.sslmanage.exceptions import APIException, AuthenticationError
from src.sslmanage.utils import HTTPClient


class UserAPI:
    """用户API端点类"""

    def __init__(self, http_client: HTTPClient, base_url: str, api_version: str):
        """
        初始化用户API

        Args:
            http_client: HTTP客户端实例
            base_url: API基础URL
            api_version: API版本
        """
        self.http_client = http_client
        self.base_url = base_url
        self.api_version = api_version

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

        url = f"{self.base_url}/api/{self.api_version}/user/info"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }

        response = self.http_client.get(url, headers=headers)
        data = response.json()

        if data.get("errCode") == 0:
            user_data = data.get("data", {})
            return UserInfo.from_dict(user_data)
        else:
            error_msg = data.get("errMsg", "获取用户信息失败")
            if data.get("errCode") == 401:
                raise AuthenticationError(f"认证失败: {error_msg}")
            else:
                raise ApiError(
                    f"API错误: {error_msg}",
                    api_code=data.get("errCode")
                )
