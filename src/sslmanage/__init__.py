"""
SSL管理SDK - 提供安全的用户认证和SSL证书管理功能

该SDK提供了完整的SSL管理解决方案，包括：
- 安全的用户认证
- 自动Token管理
- SSL证书管理
- 用户信息管理
"""

from .client import SSLManageClient
from .models.auth import UserLoginResponse
from .models.user import UserInfo
from .crypto import CryptoService
from .exceptions import (
    SDKException,
    AuthenticationError,
    NetworkError,
    APIException,
    ValidationError
)

__version__ = "1.0.0"
__author__ = "SSL Manage Team"
__email__ = "support@sslmanage.com"

__all__ = [
    "SSLManageClient",
    "UserLoginResponse",
    "UserInfo",
    "CryptoService",
    "SDKException",
    "AuthenticationError", 
    "NetworkError",
    "APIException",
    "ValidationError",
]
