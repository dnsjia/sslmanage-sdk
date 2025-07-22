"""
SSL管理SDK - 提供安全的用户认证和SSL证书管理功能

该SDK提供了完整的SSL管理解决方案，包括：
- 安全的用户认证
- 自动Token管理
- SSL证书管理
- 用户信息管理

版本2.0特性：
- 基于接口抽象的可扩展架构
- 依赖注入容器
- 异步支持
- 完善的配置管理
- 插件化设计
"""

# 导入重构后的客户端
from .client_v2 import SSLManageClient, SSLManageClientBuilder

# 导入原始客户端（向后兼容）
from .client import SSLManageClient as LegacySSLManageClient

# 导入模型
from .models.auth import UserLoginResponse
from .models.user import UserInfo
from .models.base import BaseResponse, HTTPResponse, PaginatedResponse

# 导入异常
from .exceptions import (
    SDKException,
    AuthenticationError,
    NetworkError,
    APIException,
    ValidationError,
    ConfigurationError,
    CryptoError
)

# 导入接口（供扩展使用）
from .interfaces import (
    IAuthService,
    IHTTPClient,
    ICryptoService,
    ITokenStorage,
    IConfiguration,
    ILogger
)

# 导入核心实现（供自定义使用）
from .core import (
    Configuration,
    Logger,
    ServiceContainer,
    AuthService,
    AsyncHTTPClient,
    CryptoService,
    MemoryTokenStorage,
    FileTokenStorage
)

__version__ = "2.0.0"
__author__ = "SSL Manage Team"
__email__ = "support@sslmanage.com"

__all__ = [
    # 主要客户端类
    "SSLManageClient",
    "SSLManageClientBuilder", 
    "LegacySSLManageClient",
    
    # 模型
    "UserLoginResponse",
    "UserInfo",
    "BaseResponse",
    "HTTPResponse",
    "PaginatedResponse",
    
    # 异常
    "SDKException",
    "AuthenticationError", 
    "NetworkError",
    "APIException",
    "ValidationError",
    "ConfigurationError",
    "CryptoError",
    
    # 接口
    "IAuthService",
    "IHTTPClient",
    "ICryptoService", 
    "ITokenStorage",
    "IConfiguration",
    "ILogger",
    
    # 核心实现
    "Configuration",
    "Logger",
    "ServiceContainer",
    "AuthService",
    "AsyncHTTPClient",
    "CryptoService",
    "MemoryTokenStorage",
    "FileTokenStorage",
]
