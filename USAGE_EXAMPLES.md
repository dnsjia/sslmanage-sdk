# SSL管理SDK使用示例

本文档展示了优化后的SSL管理SDK的各种使用方法，特别是针对大量API端点的请求头管理优化。

## 目录

1. [基础使用](#基础使用)
2. [请求头管理](#请求头管理)
3. [配置管理](#配置管理)
4. [SSL证书管理](#ssl证书管理)
5. [高级功能](#高级功能)
6. [最佳实践](#最佳实践)

## 基础使用

### 简单使用

```python
from sslmanage import SSLManageClient

# 创建客户端
client = SSLManageClient("https://ssl.dnsjia.com")

# 登录
result = client.login("username", "password")
if result.success:
    print("登录成功！")
    
    # 获取用户信息
    user_info = client.get_user_info()
    print(f"用户名: {user_info.username}")
    
    # 登出
    client.logout()
```

### 上下文管理器使用

```python
# 自动管理登录/登出
with SSLManageClient("https://ssl.dnsjia.com") as client:
    result = client.login("username", "password")
    if result.success:
        # 在这里进行各种操作
        user_info = client.get_user_info()
        print(f"用户: {user_info.username}")
    # 自动登出和清理资源
```

## 请求头管理

### 全局请求头配置

```python
from sslmanage import SSLManageClient
from sslmanage.utils.headers import HeaderManager

# 创建自定义请求头管理器
header_manager = HeaderManager({
    "Content-Type": "application/json",
    "User-Agent": "my-custom-sdk/1.0",
    "X-Client-Version": "1.0.0"
})

# 添加全局请求头
header_manager.update_global_headers({
    "X-Request-ID": "12345",
    "X-Client-Type": "Python-SDK"
})

# 创建客户端时使用自定义请求头管理器
client = SSLManageClient(
    "https://ssl.dnsjia.com",
    header_manager=header_manager
)
```

### 动态请求头管理

```python
# 登录后，Token会自动添加到请求头
client.login("username", "password")

# 检查当前请求头状态
headers_info = client._header_manager.get_headers_info()
print(f"Token状态: {headers_info['has_token']}")
print(f"默认请求头: {headers_info['default_headers']}")

# 临时添加特定请求头
with client._header_manager.create_request_context(
    headers={"X-Special-Request": "true"}
) as ctx:
    # 在这个上下文中，所有请求都会包含X-Special-Request头
    user_info = client.get_user_info()
```

### 批量API调用的请求头优化

```python
from sslmanage.api.endpoints.certificate import CertificateAPI
from sslmanage.utils.headers import HeaderManager

# 为大量API端点创建统一的请求头管理器
header_manager = HeaderManager({
    "Content-Type": "application/json",
    "User-Agent": "sslmanage-python-sdk/2.0",
    "X-API-Client": "batch-processor"
})

# 设置认证Token
header_manager.set_token("your_jwt_token_here")

# 创建多个API端点实例，共享同一个请求头管理器
http_client = HTTPClient()
base_url = "https://ssl.dnsjia.com"

cert_api = CertificateAPI(http_client, base_url, "v1", header_manager)
user_api = UserAPI(http_client, base_url, "v1", header_manager)
auth_api = AuthAPI(http_client, base_url, "v1", header_manager)

# 所有API调用自动使用统一的请求头
certificates = cert_api.list_certificates()
user_info = user_api.get_user_info("token")
```

## 配置管理

### 环境变量配置

```bash
# 设置环境变量
export SSLMANAGE_BASE_URL="https://ssl.dnsjia.com"
export SSLMANAGE_API_VERSION="v2"
export SSLMANAGE_TIMEOUT="30"
export SSLMANAGE_USER_AGENT="my-app/1.0"
export SSLMANAGE_LOG_LEVEL="DEBUG"
```

```python
from sslmanage.config import get_config, update_config

# 配置会自动从环境变量加载
config = get_config()
print(f"Base URL: {config.base_url}")
print(f"User Agent: {config.user_agent}")

# 运行时更新配置
update_config(
    timeout=60,
    max_retries=5,
    user_agent="updated-sdk/2.0"
)
```

### 配置文件管理

```python
from sslmanage.config import load_config_from_file, save_config_to_file

# 从JSON文件加载配置
load_config_from_file("config.json")

# 保存当前配置到文件
save_config_to_file("current_config.json")
```

配置文件示例 (`config.json`):

```json
{
  "base_url": "https://ssl.dnsjia.com",
  "api_version": "v1",
  "timeout": 30,
  "max_retries": 3,
  "user_agent": "my-ssl-manager/1.0",
  "default_headers": {
    "Content-Type": "application/json",
    "X-Client-Platform": "Python"
  },
  "log_level": "INFO",
  "verify_ssl": true,
  "require_https": true
}
```

## SSL证书管理

### 创建和管理证书

```python
from sslmanage.api.endpoints.certificate import CertificateAPI

# 使用基础API创建证书API实例
cert_api = CertificateAPI(http_client, base_url, "v1", header_manager)

# 创建证书
cert_result = cert_api.create_certificate(
    domain="example.com",
    cert_type="DV",
    validity_days=90
)

# 获取证书列表
certificates = cert_api.list_certificates(
    domain="example.com",
    status="active",
    page=1,
    page_size=20
)

# 更新证书
cert_api.update_certificate(
    cert_id="cert123",
    auto_renew=True,
    notification_email="admin@example.com"
)

# 下载证书
cert_data = cert_api.download_certificate("cert123", "pem")
with open("certificate.pem", "wb") as f:
    f.write(cert_data)
```

### 批量操作

```python
# 批量续期证书
cert_ids = ["cert1", "cert2", "cert3"]
result = cert_api.bulk_operations("renew", cert_ids)

# 搜索证书
search_results = cert_api.search_certificates(
    query="example.com",
    search_fields=["domain", "organization"],
    page=1,
    page_size=10
)

# 获取统计信息
stats = cert_api.get_certificate_statistics("30d")
print(f"30天内过期的证书: {stats['expiring_count']}")
```

## 高级功能

### 请求上下文管理

```python
# 为特定请求使用临时配置
with cert_api.create_request_context(
    headers={"X-Priority": "high"},
    temp_user_agent="emergency-client/1.0"
):
    # 这个请求会使用临时的请求头
    urgent_cert = cert_api.get_certificate("urgent_cert_id")

# 请求上下文结束后，恢复原始配置
normal_cert = cert_api.get_certificate("normal_cert_id")
```

### 自定义错误处理

```python
from sslmanage.api.base import BaseAPI

class CustomCertificateAPI(BaseAPI):
    def custom_error_handler(self, data):
        """自定义错误处理"""
        error_code = data.get("errCode")
        if error_code == 1001:
            return ValueError("域名格式错误")
        elif error_code == 1002:
            return PermissionError("权限不足")
        return None
    
    def get_certificate_safe(self, cert_id):
        """使用自定义错误处理获取证书"""
        return self.get(
            f"/certificates/{cert_id}",
            error_handler=self.custom_error_handler
        )
```

### 分页数据处理

```python
# 获取单页数据
page_data = cert_api.get_paginated("/certificates", page=1, page_size=50)

# 获取所有页面的数据
all_certificates = cert_api.get_all_pages(
    "/certificates",
    page_size=100,
    max_pages=10  # 限制最大页数
)

print(f"总共获取了 {len(all_certificates)} 个证书")
```

### 原始响应处理

```python
# 获取原始HTTP响应
raw_response = cert_api.get_raw("/certificates/cert123")
print(f"状态码: {raw_response.status_code}")
print(f"响应头: {raw_response.headers}")

# 手动处理响应
if raw_response.status_code == 200:
    data = raw_response.json()
    # 自定义处理逻辑
```

## 最佳实践

### 1. 单例模式使用请求头管理器

```python
# 在应用程序启动时创建全局请求头管理器
from sslmanage.utils.headers import HeaderManager

# 全局请求头管理器
global_header_manager = HeaderManager({
    "Content-Type": "application/json",
    "User-Agent": "my-app-ssl-manager/1.0",
    "X-Client-ID": "unique-client-id"
})

# 在所有API实例中共享使用
def create_api_client():
    http_client = HTTPClient()
    return {
        'cert_api': CertificateAPI(http_client, base_url, "v1", global_header_manager),
        'user_api': UserAPI(http_client, base_url, "v1", global_header_manager),
        'auth_api': AuthAPI(http_client, base_url, "v1", global_header_manager)
    }
```

### 2. 错误处理和重试

```python
import time
from sslmanage.exceptions import NetworkError, AuthenticationError

def robust_api_call(api_func, max_retries=3, backoff_factor=1.0):
    """带重试的API调用"""
    for attempt in range(max_retries):
        try:
            return api_func()
        except NetworkError as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(backoff_factor * (2 ** attempt))
        except AuthenticationError:
            # 认证错误不重试
            raise
```

### 3. 批量处理优化

```python
def process_certificates_in_batches(cert_api, cert_ids, batch_size=10):
    """分批处理证书，避免请求过载"""
    results = []
    
    for i in range(0, len(cert_ids), batch_size):
        batch = cert_ids[i:i + batch_size]
        
        # 使用批量API
        batch_result = cert_api.bulk_operations("verify", batch)
        results.append(batch_result)
        
        # 避免请求过于频繁
        time.sleep(0.1)
    
    return results
```

### 4. 配置管理最佳实践

```python
from sslmanage.config import get_config, update_config

def setup_production_config():
    """生产环境配置"""
    update_config(
        timeout=60,           # 生产环境增加超时时间
        max_retries=5,        # 增加重试次数
        log_level="WARNING",  # 减少日志输出
        verify_ssl=True,      # 强制SSL验证
        require_https=True,   # 要求HTTPS
        connection_pool_size=20  # 增加连接池大小
    )

def setup_development_config():
    """开发环境配置"""
    update_config(
        timeout=30,
        max_retries=2,
        log_level="DEBUG",    # 详细日志
        verify_ssl=False,     # 开发环境可以禁用SSL验证
        require_https=False
    )
```

### 5. 资源管理

```python
class SSLManagerSession:
    """SSL管理器会话管理"""
    
    def __init__(self, base_url):
        self.client = SSLManageClient(base_url)
        self.apis = {}
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # 自动清理资源
        if hasattr(self.client, '_http_client'):
            self.client._http_client.close()
    
    def login(self, username, password):
        result = self.client.login(username, password)
        if result.success:
            # 初始化所有API端点
            self.apis['cert'] = CertificateAPI(
                self.client._http_client,
                self.client._base_url,
                self.client._api_version,
                self.client._header_manager
            )
        return result
    
    def get_cert_api(self):
        return self.apis.get('cert')

# 使用示例
with SSLManagerSession("https://ssl.dnsjia.com") as session:
    session.login("username", "password")
    cert_api = session.get_cert_api()
    
    # 进行证书操作
    certificates = cert_api.list_certificates()
    # 会话结束时自动清理资源
```

这个优化后的架构解决了以下关键问题：

1. **请求头重复定义问题** - 通过HeaderManager统一管理
2. **Token自动注入** - 登录后自动设置到所有API请求
3. **扩展性** - 新增API端点只需继承BaseAPI即可
4. **配置管理** - 支持环境变量、配置文件等多种配置方式
5. **线程安全** - 请求头管理器使用线程锁保证安全
6. **资源管理** - 支持上下文管理器自动清理
7. **错误处理** - 统一的错误处理和重试机制