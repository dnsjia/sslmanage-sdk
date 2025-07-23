# SSLManage-SDK

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

一个现代化的Python SDK，提供安全的用户认证和SSL证书管理功能。

## ✨ 特性

- 🔐 **安全认证**: 支持密码加密传输和Token管理
- 🚀 **高性能**: 自动重试机制和连接池优化
- 🛡️ **类型安全**: 完整的类型注解支持
- 🔧 **易于使用**: 简洁的API设计和上下文管理器支持
- 📦 **零依赖**: 可在无外部依赖的环境中运行
- 🎯 **现代化**: 符合Python 3.8+最佳实践

## 🚀 快速开始

### 安装

```bash
# 基础安装（无外部依赖）
pip install sslmanage-sdk

# 完整功能安装
pip install sslmanage-sdk[all]
```

### 基本使用

```python
from sslmanage import SSLManageClient

# 创建客户端
client = SSLManageClient("https://api.example.com")

# 用户登录
result = client.login("username", "password")
if result.success:
    print("登录成功!")
    
    # 获取用户信息
    user_info = client.get_user_info()
    print(f"用户: {user_info.username}")
    
    # 登出
    client.logout()
```

### 使用上下文管理器

```python
from sslmanage import SSLManageClient

# 自动资源管理
with SSLManageClient("https://api.example.com") as client:
    result = client.login("username", "password")
    if result.success:
        user_info = client.get_user_info()
        print(f"用户: {user_info.username}")
    # 自动登出和清理资源
```

### 高级配置

```python
import logging

# 自定义配置
client = SSLManageClient(
    base_url="https://api.example.com",
    api_version="v1",
    timeout=30,
    max_retries=5,
    logger=logging.getLogger("my_app")
)

# 检查状态
print(f"认证状态: {client.is_authenticated}")
print(f"Token信息: {client.token_info}")
print(f"HTTP后端: {client._http_client.backend}")
print(f"加密方法: {client._crypto_service.encryption_method}")
```

## 📖 API文档

### SSLManageClient

主客户端类，提供所有核心功能。

#### 方法

- `login(username, password)` - 用户登录
- `logout()` - 用户登出  
- `get_user_info()` - 获取用户信息
- `is_authenticated` - 检查认证状态（属性）
- `token_info` - 获取Token信息（属性）

#### 参数

- `base_url` - API服务地址（必须使用HTTPS）
- `api_version` - API版本，默认为"v1"
- `timeout` - 请求超时时间，默认10秒
- `max_retries` - 最大重试次数，默认3次

### 异常处理

```python
from sslmanage import SSLManageClient
from sslmanage.exceptions import (
    AuthenticationError,
    NetworkError,
    APIException,
    ValidationError
)

try:
    client = SSLManageClient("https://api.example.com")
    result = client.login("user", "pass")
except ValidationError as e:
    print(f"参数错误: {e}")
except NetworkError as e:
    print(f"网络错误: {e}")
except AuthenticationError as e:
    print(f"认证失败: {e}")
except APIException as e:
    print(f"API错误: {e}")
```

## 🔧 开发

### 环境设置

```bash
# 克隆仓库
git clone https://github.com/dnsjia/sslmanage-sdk.git
cd sslmanage-sdk

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e .[dev]
```

### 运行测试

```bash
# 运行基础测试
python tests.py

# 运行完整测试套件（如果安装了pytest）
pytest tests/
```

### 代码格式化

```bash
# 格式化代码
black src/ tests/
isort src/ tests/

# 类型检查
mypy src/
```

## 📋 依赖说明

### 核心依赖（可选）

- `requests>=2.25.0` - HTTP客户端（推荐）
- `cryptography>=3.4.8` - 加密功能（推荐）
- `urllib3>=1.26.0` - HTTP底层支持

### Fallback机制

当外部依赖不可用时，SDK会自动降级：

- **HTTP请求**: `requests` → `urllib`（标准库）
- **数据加密**: `cryptography` → `hashlib + base64`（标准库）

这确保SDK在任何Python 3.8+环境中都能正常工作。

## 🤝 贡献

欢迎提交Issue和Pull Request！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🔗 相关链接

- [文档](https://sslmanage-sdk.readthedocs.io/)
- [问题反馈](https://github.com/dnsjia/sslmanage-sdk/issues)
- [更新日志](https://github.com/dnsjia/sslmanage-sdk/blob/main/CHANGELOG.md)

## 📊 状态

- ✅ 核心功能完成
- ✅ 类型注解支持
- ✅ 异常处理完善
- ✅ 文档完整
- 🚧 SSL证书管理（开发中）
- 🚧 异步支持（计划中）
