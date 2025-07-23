"""
SSL管理SDK主客户端

提供统一的SDK接口，整合所有功能模块。
"""

import time
import logging
from typing import Optional, Dict, Any
from contextlib import contextmanager

from .models.auth import UserLoginResponse
from .models.user import UserInfo
from .exceptions import AuthenticationError, ValidationError
from .crypto import CryptoService
from .utils.validators import URLValidator, InputValidator
from .utils.http_client import HTTPClient
from .utils.headers import HeaderManager
from .api.endpoints.auth import AuthAPI
from .api.endpoints.user import UserAPI

__version__ = "1.0.0"


class SSLManageClient:
    """
    SSL管理SDK主客户端类

    提供安全的用户认证和SSL证书管理功能，包括：
    - 用户登录认证（密码加密传输）
    - Token自动管理（存储、过期检查）
    - 用户信息获取
    - 安全登出
    - SSL证书管理（后续扩展）

    Example:
        >>> client = SSLManageClient("https://ssl.dnsjia.com")
        >>> with client:
        >>>     result = client.login("username", "password")
        >>>     if result.success:
        >>>         user_info = client.get_user_info()
        >>>         print(user_info.username)
    """

    def __init__(
        self,
        base_url: str,
        *,
        api_version: str = "v1",
        timeout: int = 10,
        max_retries: int = 3,
        crypto_service: Optional[CryptoService] = None,
        logger: Optional[logging.Logger] = None,
        **kwargs
    ):
        """
        初始化SSL管理客户端

        Args:
            base_url: 后端服务地址，必须以https开头
            api_version: API版本，默认为v1
            timeout: 请求超时时间（秒），默认10秒
            max_retries: 网络请求最大重试次数，默认3次
            crypto_service: 可选的加密服务实例
            logger: 可选的日志记录器
            **kwargs: 其他配置参数

        Raises:
            ValidationError: 参数验证失败
            ConfigurationError: 配置错误
        """
        self._validate_init_params(base_url, timeout, api_version, max_retries)

        self._base_url = base_url.rstrip("/")
        self._api_version = api_version.strip()
        self._timeout = timeout
        self._max_retries = max_retries
        self._logger = logger or self._setup_logger()

        # 初始化服务组件
        self._crypto_service = crypto_service or CryptoService()
        self._http_client = HTTPClient(
            timeout=timeout,
            max_retries=max_retries,
            logger=self._logger
        )

        # 初始化请求头管理器
        self._header_manager = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "sslmanage-python-sdk"
        })

        # 初始化API端点（共享请求头管理器）
        self._auth_api = AuthAPI(
            self._http_client, 
            self._base_url, 
            self._api_version,
            self._header_manager
        )
        self._user_api = UserAPI(
            self._http_client, 
            self._base_url, 
            self._api_version,
            self._header_manager
        )

        # Token管理
        self._token: Optional[str] = None
        self._token_expires_at: Optional[float] = None

        self._logger.info(f"SSL管理客户端初始化完成，版本: {__version__}")

    @staticmethod
    def _setup_logger() -> logging.Logger:
        """设置默认日志记录器"""
        logger = logging.getLogger(__name__)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

    def _validate_init_params(
        self,
        base_url: str,
        timeout: int,
        api_version: str,
        max_retries: int
    ) -> None:
        """验证初始化参数"""
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValidationError("base_url必须为非空字符串")

        if not URLValidator.validate_url(base_url, require_https=True):
            raise ValidationError("base_url必须使用HTTPS协议且格式正确")

        if not isinstance(timeout, int) or timeout <= 0:
            raise ValidationError("超时时间必须为正整数")

        if not isinstance(api_version, str) or not api_version.strip():
            raise ValidationError("API版本必须为非空字符串")

        if not isinstance(max_retries, int) or max_retries < 0:
            raise ValidationError("重试次数必须为非负整数")

    @property
    def is_authenticated(self) -> bool:
        """检查用户是否已认证"""
        return self._check_token_validity()

    @property
    def token_info(self) -> Dict[str, Any]:
        """获取Token信息（调试用）"""
        if not self._token:
            return {"authenticated": False, "message": "未登录"}

        remaining_time = 0
        if self._token_expires_at:
            remaining_time = max(0, int(self._token_expires_at - time.time()))

        return {
            "authenticated": True,
            "expires_in": remaining_time,
            "token_length": len(self._token) if self._token else 0
        }

    def _check_token_validity(self) -> bool:
        """检查Token是否有效"""
        if not self._token:
            self._logger.debug("Token不存在，验证失败")
            return False

        if self._token_expires_at and time.time() >= self._token_expires_at:
            self._logger.info("Token已过期，自动清除")
            self._clear_token()
            return False

        self._logger.debug("Token验证通过")
        return True

    def _clear_token(self) -> None:
        """清除Token信息"""
        self._token = None
        self._token_expires_at = None
        # 同步清除请求头管理器中的Token
        self._header_manager.clear_token()

    def login(self, username: str, password: str) -> UserLoginResponse:
        """
        用户登录接口

        Args:
            username: 用户名
            password: 密码

        Returns:
            UserLoginResponse: 登录结果

        Raises:
            ValidationError: 参数验证失败
            NetworkError: 网络请求失败
            APIException: API返回错误
        """
        try:
            # 参数验证
            username = InputValidator.sanitize_string(username)
            if not username or not password:
                raise ValidationError("用户名和密码不能为空")

            # 加密密码
            encrypted_password = self._crypto_service.encrypt(password)

            # 调用认证API
            response = self._auth_api.login(username, password, encrypted_password)

            # 如果登录成功，存储Token信息
            if response.success and response.token:
                self._token = response.token
                self._token_expires_at = time.time() + (response.expires_in or 3600)
                # 同步Token到请求头管理器
                self._header_manager.set_token(self._token)
                self._logger.info(f"用户 {username} 登录成功")

            return response

        except Exception as e:
            self._logger.error(f"登录失败: {str(e)}")
            raise

    def logout(self) -> UserLoginResponse:
        """
        用户登出

        Returns:
            UserLoginResponse: 登出结果
        """
        try:
            response = self._auth_api.logout(self._token)

            # 无论结果如何，都清除本地Token
            self._clear_token()
            self._logger.info("用户登出")

            return response

        except Exception as e:
            # 即使出现异常，也要清除本地Token
            self._clear_token()
            self._logger.warning(f"登出时发生异常，但已清除本地Token: {str(e)}")
            return UserLoginResponse.create_failure(f"登出异常: {str(e)}")

    def get_user_info(self) -> UserInfo:
        """
        获取用户信息

        Returns:
            UserInfo: 用户信息对象

        Raises:
            AuthenticationError: Token无效或过期
            NetworkError: 网络请求失败
            APIException: API返回错误
        """
        if not self._check_token_validity():
            raise AuthenticationError("Token无效或已过期，请重新登录")

        try:
            return self._user_api.get_user_info(self._token)
        except Exception as e:
            self._logger.error(f"获取用户信息失败: {str(e)}")
            raise

    def refresh_token(self) -> bool:
        """
        刷新Token（如果支持）
        
        Returns:
            bool: 是否刷新成功
        """
        # 这里可以实现Token刷新逻辑
        # 目前返回False表示不支持自动刷新
        return False

    @contextmanager
    def session(self):
        """
        会话上下文管理器
        
        Example:
            >>> with client.session():
            >>>     result = client.login("user", "pass")
            >>>     # 自动处理清理工作
        """
        try:
            yield self
        finally:
            if self.is_authenticated:
                try:
                    self.logout()
                except Exception:
                    pass

    def __enter__(self):
        """上下文管理器入口"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出，自动清理资源"""
        try:
            if self.is_authenticated:
                self.logout()
        except Exception:
            pass  # 忽略清理时的异常

        if self._http_client:
            self._http_client.close()

        self._logger.info("SSL管理客户端已清理资源")

    def __repr__(self) -> str:
        """对象字符串表示"""
        return f"SSLManageClient(base_url='{self._base_url}', authenticated={self.is_authenticated})"


# 为了向后兼容，保留原来的类名
UserLoginSDK = SSLManageClient
