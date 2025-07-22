"""
认证相关API端点

实现用户登录、登出等认证功能。
"""

import time
from typing import Dict, Any
from src.sslmanage.models import UserLoginResponse
from src.sslmanage.exceptions import APIException, ValidationError
from src.sslmanage.utils import HTTPClient
from src.sslmanage.utils import InputValidator


class AuthAPI:
    """认证API端点类"""

    def __init__(self, http_client: HTTPClient, base_url: str, api_version: str):
        """
        初始化认证API

        Args:
            http_client: HTTP客户端实例
            base_url: API基础URL
            api_version: API版本
        """
        self.http_client = http_client
        self.base_url = base_url
        self.api_version = api_version

    def login(self, username: str, password: str, encrypted_password: str) -> UserLoginResponse:
        """
        用户登录

        Args:
            username: 用户名
            password: 原始密码（用于验证）
            encrypted_password: 加密后的密码

        Returns:
            UserLoginResponse: 登录响应

        Raises:
            ValidationError: 参数验证失败
            APIException: API调用失败
        """
        # 参数验证
        username = InputValidator.sanitize_string(username)
        if not username or not password:
            raise ValidationError("用户名和密码不能为空")

        if not InputValidator.validate_username(username):
            raise ValidationError("用户名格式不正确")

        url = f"{self.base_url}/api/{self.api_version}/user/login"
        payload = {
            "username": username,
            "password": encrypted_password
        }

        response = self.http_client.post(url, json=payload)
        data = response.json()

        if data.get("errCode") == 0:
            # 提取token和过期时间
            token_data = data.get("data", {})
            token = token_data.get("token")
            expires_in = token_data.get("expires_in", 3600)

            return UserLoginResponse.create_success(
                message="登录成功",
                token=token,
                expires_in=expires_in
            )
        else:
            return UserLoginResponse.create_failure(
                message=data.get("errMsg", "登录失败"),
                error_code=str(data.get("errCode"))
            )

    def logout(self, token: str) -> UserLoginResponse:
        """
        用户登出

        Args:
            token: 访问令牌

        Returns:
            UserLoginResponse: 登出响应
        """
        if not token:
            return UserLoginResponse.create_success(message="未登录或Token已失效")

        url = f"{self.base_url}/api/{self.api_version}/user/logout"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }

        try:
            response = self.http_client.post(url, headers=headers)

            if response.status_code in (200, 401):
                return UserLoginResponse.create_success(message="登出成功")
            else:
                return UserLoginResponse.create_failure(
                    message=f"登出失败: HTTP {response.status_code}"
                )
        except Exception as e:
            return UserLoginResponse.create_failure(
                message=f"登出请求失败: {str(e)}"
            )
