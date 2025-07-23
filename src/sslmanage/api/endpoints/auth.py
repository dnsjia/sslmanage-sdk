"""
认证相关API端点

实现用户登录、登出等认证功能。
"""

from typing import Optional
from ...models.auth import UserLoginResponse
from ...exceptions import ValidationError
from ...utils.http_client import HTTPClient
from ...utils.validators import InputValidator
from ...utils.headers import HeaderManager
from ..base import BaseAPI


class AuthAPI(BaseAPI):
    """认证API端点类"""

    def __init__(self, 
                 http_client: HTTPClient, 
                 base_url: str, 
                 api_version: str,
                 header_manager: Optional[HeaderManager] = None):
        """
        初始化认证API

        Args:
            http_client: HTTP客户端实例
            base_url: API基础URL
            api_version: API版本
            header_manager: 请求头管理器
        """
        super().__init__(http_client, base_url, api_version, header_manager)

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

        payload = {
            "username": username,
            "password": encrypted_password
        }

        try:
            # 使用基础类的post_public方法（登录不需要认证）
            data = self.post_public("/user/login", json=payload)

            # 提取token和过期时间
            token_data = data.get("data", {})
            token = token_data.get("token")
            expires_in = token_data.get("expires_in", 3600)

            return UserLoginResponse.create_success(
                message="登录成功",
                token=token,
                expires_in=expires_in
            )
        except Exception as e:
            return UserLoginResponse.create_failure(
                message=f"登录失败: {str(e)}",
                error_code="LOGIN_ERROR"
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

        # 临时设置token进行登出请求
        original_token = self.get_token()
        self.set_token(token)

        try:
            # 使用基础类的post方法，自动处理认证头
            self.post("/user/logout", expected_status=[200, 401])
            return UserLoginResponse.create_success(message="登出成功")
        except Exception as e:
            return UserLoginResponse.create_failure(
                message=f"登出请求失败: {str(e)}"
            )
        finally:
            # 恢复原始token（如果有的话）
            self.set_token(original_token)
