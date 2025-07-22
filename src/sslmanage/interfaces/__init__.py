"""
接口定义模块

定义SDK中所有的接口抽象，实现业务逻辑与具体实现的解耦。
"""

from .auth_interface import IAuthService
from .http_interface import IHTTPClient
from .crypto_interface import ICryptoService
from .storage_interface import ITokenStorage
from .config_interface import IConfiguration
from .logger_interface import ILogger

__all__ = [
    "IAuthService",
    "IHTTPClient", 
    "ICryptoService",
    "ITokenStorage",
    "IConfiguration",
    "ILogger",
]