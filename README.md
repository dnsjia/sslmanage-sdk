# SSLManage-SDK

一个功能强大的SSL证书管理Python SDK，提供安全的用户认证和完整的SSL证书管理解决方案。

## 🚀 特性

- 🔐 **安全认证**: 密码加密传输，支持自定义加密算法
- 🎫 **智能Token管理**: 自动Token存储、过期检查和刷新
- 🔄 **网络重试机制**: 自动重试失败的网络请求
- 📝 **完整类型注解**: 提供完整的类型提示支持
- 🧪 **全面测试覆盖**: 包含单元测试和集成测试
- 📚 **详细文档**: 提供完整的API文档和使用示例
- 🛠️ **模块化设计**: 清晰的代码结构，易于扩展和维护

## 📦 安装

```bash
pip install sslmanage-sdk
```

## 🔧 快速开始

### 基本使用

```python
from sslmanage import SSLManageClient

# 初始化客户端
client = SSLManageClient(base_url="https://your-api.com")

# 用户登录
result = client.login(username="your_username", password="your_password")
if result.success:
    print("登录成功!")
    
    # 获取用户信息
    user_info = client.get_user_info()
    print(f"用户名: {user_info.username}")
    
    # 登出
    logout_result = client.logout()
    print(logout_result.message)
