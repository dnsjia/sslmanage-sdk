# SSLManage SDK 2.0 - 重构版本说明文档

## 概述

SSLManage SDK 2.0 是一个经过完全重构的Python SDK，提供安全的用户认证和SSL证书管理功能。新版本采用了现代化的软件架构设计，具有高度的可扩展性和可维护性。

## 🚀 新版本特性

### 1. 基于接口抽象的架构
- 所有核心功能都通过接口定义
- 支持依赖注入，便于测试和扩展
- 业务逻辑与具体实现完全解耦

### 2. 异步支持
- 全面支持异步操作，提高性能
- 兼容asyncio生态系统
- 支持同步和异步两种使用方式

### 3. 可扩展的插件架构
- 服务容器管理所有组件
- 支持自定义实现替换默认组件
- 灵活的配置管理系统

### 4. 完善的配置管理
- 支持多种配置源：文件、环境变量、代码
- 层级配置结构
- 配置验证和默认值

### 5. 统一的错误处理
- 结构化异常体系
- 详细的错误信息和错误代码
- 支持错误链追踪

## 📦 安装

```bash
pip install sslmanage-sdk>=2.0.0
```

## 🔧 快速开始

### 基本使用

```python
import asyncio
from sslmanage import SSLManageClient

async def main():
    # 创建客户端
    client = SSLManageClient("https://your-api.com")
    
    try:
        # 用户登录
        result = await client.login("username", "password")
        if result.success:
            print("登录成功!")
            
            # 获取用户信息
            user_info = await client.get_user_info()
            print(f"用户名: {user_info.username}")
            
        # 登出
        await client.logout()
        
    finally:
        client.close()

# 运行异步代码
asyncio.run(main())
```

### 使用构建器模式

```python
from sslmanage import SSLManageClientBuilder

# 使用构建器创建客户端
client = (SSLManageClientBuilder()
    .base_url("https://your-api.com")
    .config("api.timeout", 30)
    .config("logging.level", "DEBUG")
    .build())
```

### 配置管理

```python
# 从文件加载配置
client.load_config_from_file("config.yaml")

# 从环境变量加载配置
client.load_config_from_env("MYAPP_")

# 动态设置配置
client.configure("api.max_retries", 5)
```

## 🏗️ 架构设计

### 接口层 (interfaces/)
定义所有的抽象接口，实现业务逻辑与具体实现的解耦：

- `IAuthService`: 认证服务接口
- `IHTTPClient`: HTTP客户端接口
- `ICryptoService`: 加密服务接口
- `ITokenStorage`: 令牌存储接口
- `IConfiguration`: 配置管理接口
- `ILogger`: 日志记录接口

### 核心实现层 (core/)
提供接口的具体实现：

- `AuthService`: 认证服务实现
- `AsyncHTTPClient`: 异步HTTP客户端
- `CryptoService`: 加密服务实现
- `MemoryTokenStorage/FileTokenStorage`: 令牌存储实现
- `Configuration`: 配置管理实现
- `Logger`: 日志记录实现
- `ServiceContainer`: 依赖注入容器

### 模型层 (models/)
定义数据结构和业务模型：

- `BaseResponse`: 基础响应结构
- `HTTPResponse`: HTTP响应封装
- `UserLoginResponse`: 登录响应模型
- `UserInfo`: 用户信息模型

### 异常层 (exceptions/)
统一的异常处理体系：

- `SDKException`: 基础异常类
- `AuthenticationError`: 认证异常
- `NetworkError`: 网络异常
- `ValidationError`: 验证异常
- `ConfigurationError`: 配置异常
- `CryptoError`: 加密异常

## 🔧 高级用法

### 自定义服务实现

```python
from sslmanage import SSLManageClientBuilder, ITokenStorage
from datetime import datetime
from typing import Optional, Dict, Any

class RedisTokenStorage(ITokenStorage):
    """Redis令牌存储实现"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
    
    def store_token(self, token: str, expires_at: Optional[datetime] = None, 
                   metadata: Optional[Dict[str, Any]] = None) -> None:
        # Redis存储实现
        pass
    
    # 实现其他抽象方法...

# 使用自定义存储
client = (SSLManageClientBuilder()
    .base_url("https://your-api.com")
    .with_custom_service(ITokenStorage, RedisTokenStorage(redis_client))
    .build())
```

### 自定义HTTP客户端

```python
from sslmanage.interfaces import IHTTPClient
from sslmanage.models.base import HTTPResponse

class CustomHTTPClient(IHTTPClient):
    """自定义HTTP客户端实现"""
    
    async def request(self, method: str, url: str, **kwargs) -> HTTPResponse:
        # 自定义HTTP请求实现
        pass
    
    # 实现其他抽象方法...

# 注册自定义HTTP客户端
client = (SSLManageClientBuilder()
    .base_url("https://your-api.com")
    .with_custom_service(IHTTPClient, CustomHTTPClient())
    .build())
```

### 配置文件示例

**config.yaml**
```yaml
api:
  version: "v1"
  timeout: 30
  max_retries: 5
  base_url: "https://your-api.com"

security:
  encryption_algorithm: "AES-256-GCM"
  token_expiry: 7200
  auto_refresh: true

logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: "/var/log/sslmanage.log"

storage:
  type: "file"
  file_path: "~/.sslmanage/tokens.json"
```

**config.json**
```json
{
  "api": {
    "version": "v1",
    "timeout": 30,
    "max_retries": 5,
    "base_url": "https://your-api.com"
  },
  "security": {
    "encryption_algorithm": "AES-256-GCM",
    "token_expiry": 7200,
    "auto_refresh": true
  },
  "logging": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "/var/log/sslmanage.log"
  },
  "storage": {
    "type": "file",
    "file_path": "~/.sslmanage/tokens.json"
  }
}
```

### 环境变量配置

```bash
export SSLMANAGE_API_BASE_URL="https://your-api.com"
export SSLMANAGE_API_TIMEOUT=30
export SSLMANAGE_API_MAX_RETRIES=5
export SSLMANAGE_LOGGING_LEVEL="DEBUG"
export SSLMANAGE_STORAGE_TYPE="file"
export SSLMANAGE_STORAGE_FILE_PATH="~/.sslmanage/tokens.json"
```

## 🧪 测试支持

### 模拟服务

```python
from sslmanage import SSLManageClientBuilder
from sslmanage.interfaces import IAuthService
from sslmanage.models.auth import UserLoginResponse

class MockAuthService(IAuthService):
    """模拟认证服务（用于测试）"""
    
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        if username == "test" and password == "password":
            return UserLoginResponse.create_success(
                message="登录成功",
                token="mock_token",
                expires_in=3600
            )
        return UserLoginResponse.create_failure("登录失败")
    
    # 实现其他抽象方法...

# 在测试中使用模拟服务
client = (SSLManageClientBuilder()
    .base_url("https://test-api.com")
    .with_custom_service(IAuthService, MockAuthService())
    .build())
```

## 🔄 从1.x版本迁移

### 向后兼容性

SDK 2.0 保持了与1.x版本的向后兼容性：

```python
# 1.x版本代码仍然可以工作
from sslmanage import LegacySSLManageClient

client = LegacySSLManageClient("https://your-api.com")
result = client.login("username", "password")
```

### 迁移建议

1. **逐步迁移**: 可以在同一项目中同时使用新旧版本
2. **异步优先**: 新功能优先使用异步版本
3. **配置外部化**: 将配置移到外部文件或环境变量
4. **依赖注入**: 使用依赖注入提高代码的可测试性

## 📋 最佳实践

### 1. 使用异步上下文管理器

```python
async with SSLManageClient("https://your-api.com") as client:
    result = await client.login("username", "password")
    # 自动处理资源清理
```

### 2. 配置管理

```python
# 推荐：使用配置文件
client = (SSLManageClientBuilder()
    .base_url("https://your-api.com")
    .config_from_file("config.yaml")
    .config_from_env("MYAPP_")
    .build())
```

### 3. 错误处理

```python
from sslmanage.exceptions import AuthenticationError, NetworkError

try:
    result = await client.login("username", "password")
except AuthenticationError as e:
    print(f"认证失败: {e.message}")
except NetworkError as e:
    print(f"网络错误: {e.message}")
```

### 4. 日志记录

```python
from sslmanage.interfaces import LogLevel

# 配置日志级别
client.configure("logging.level", LogLevel.DEBUG.value)
```

## 🔒 安全考虑

1. **密码加密**: 所有密码在传输前都会被加密
2. **令牌安全**: 支持安全的令牌存储和自动过期
3. **HTTPS强制**: 强制使用HTTPS协议
4. **配置验证**: 自动验证配置的安全性

## 📚 API参考

详细的API文档请参考：
- [接口定义](./interfaces.md)
- [核心实现](./core.md)
- [模型定义](./models.md)
- [异常处理](./exceptions.md)

## 🤝 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 创建Pull Request

## 📄 许可证

MIT License

## 📞 支持

- 邮箱: support@sslmanage.com
- 文档: https://sslmanage-sdk.readthedocs.io/
- 问题反馈: https://github.com/dnsjia/sslmanage-sdk/issues