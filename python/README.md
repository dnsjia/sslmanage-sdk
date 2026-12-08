# SSL管理系统 Python SDK

SSL管理系统的官方Python SDK，提供完整的API调用功能。

## 安装

### 使用pip安装

```bash
# 从 Git Tag 安装
pip install "git+https://github.com/dnsjia/sslmanage-sdk.git@python/v1.1.0#subdirectory=python"
```

### 从源码安装

```bash
git clone https://github.com/dnsjia/sslmanage-sdk.git
cd sslmanage-sdk/python
pip install -e .
```

## 快速开始

### 1. 创建客户端

```python
from sslmanage_sdk import Client

# 创建客户端
client = Client(
    base_url="https://ssl.dnsjia.com",  # API基础URL
    access_key_id="ak_your_access_key_id",  # AccessKey ID
    secret_key="sk_your_secret_key",        # Secret Key
    timeout=30  # 请求超时时间（秒）
)

# 测试连接
if client.test_connection():
    print("连接成功!")
else:
    print("连接失败!")
```

### 2. SSL证书管理

```python
# 获取证书列表
result = client.ssl.list_certificates(page=1, page_size=10, keyword="")
print(f"证书总数: {result['total']}")

for cert in result['certificates']:
    print(f"- {cert.domain} (ID: {cert.id}, 状态: {cert.status})")

# 获取证书详情
cert = client.ssl.get_certificate(123)
print(f"证书详情: {cert.domain}")

# 下载证书
cert_data = client.ssl.download_certificate(123, "nginx")
print(f"证书大小: {len(cert_data)} 字节")

# 保存证书到文件
client.ssl.save_certificate(123, "certificate.zip", "nginx")
print("证书已保存到 certificate.zip")

# 获取活跃证书
active_certs = client.ssl.list_active_certificates()
print(f"活跃证书数量: {len(active_certs)}")

# 续签与部署信息
status = client.ssl.get_renew_status(123)
if status.can_renew:
    client.ssl.manual_renew(123)

for deployment in client.ssl.list_deployments(123):
    print(f"- {deployment.provider}/{deployment.product}: {deployment.status}")
```

### 3. AccessKey 管理

```python
# 创建一个仅有证书只读权限的 AccessKey
created = client.access_key.create_access_key(
    name="ci-readonly",
    description="CI 流水线只读密钥",
    permissions={"ssl": ["read"]},
    ip_whitelist=["10.0.0.0/8"],
)
print(created.access_key_id, created.secret_key)  # SecretKey 仅创建时返回一次

# 列表与更新
keys = client.access_key.list_access_keys(page=1, page_size=10)
key = client.access_key.get_access_key(created.access_key_id)
client.access_key.update_access_key(
    created.access_key_id,
    name="ci-readonly",
    permissions={"ssl": ["read", "create"]},
)
client.access_key.update_access_key_status(created.access_key_id, False)

# 使用日志
logs = client.access_key.list_usage_logs(created.access_key_id)
for item in logs['logs']:
    print(item.method, item.api_path, item.status_code)
```

## 环境变量配置

为了安全，建议使用环境变量配置：

```bash
export SSLMANAGE_BASE_URL="https://your-ssl-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_your_access_key_id"
export SSLMANAGE_SECRET_KEY="sk_your_secret_key"
```

然后在代码中读取：

```python
import os
from sslmanage_sdk import Client

client = Client(
    base_url=os.getenv("SSLMANAGE_BASE_URL"),
    access_key_id=os.getenv("SSLMANAGE_ACCESS_KEY_ID"),
    secret_key=os.getenv("SSLMANAGE_SECRET_KEY")
)
```

## API 文档

### 客户端方法

- `Client(base_url, access_key_id, secret_key, timeout=30)` - 创建客户端
- `test_connection() -> bool` - 测试连接

### SSL证书管理

- `ssl.create_certificate(domain, dns_provider_id, email, ...) -> bool` - 申请证书
- `ssl.list_certificates(page=1, page_size=10, keyword="") -> dict` - 获取证书列表
- `ssl.get_certificate(certificate_id) -> CertificateDetail` - 获取证书详情
- `ssl.get_download_url(certificate_id, web_server="nginx") -> str` - 获取证书下载地址
- `ssl.download_certificate(certificate_id, web_server="nginx") -> bytes` - 下载证书
- `ssl.save_certificate(certificate_id, file_path, web_server="nginx")` - 下载并保存证书
- `ssl.list_active_certificates() -> List[SSLCertificate]` - 获取活跃证书
- `ssl.list_logs(domain, page=1, page_size=10) -> dict` - 证书操作日志
- `ssl.manual_renew(certificate_id) -> bool` - 手动续签
- `ssl.get_renew_status(certificate_id) -> RenewStatus` - 续签状态
- `ssl.list_deployments(certificate_id) -> List[DeploymentSummary]` - 部署详情
- `ssl.update_remark(certificate_id, remark) -> bool` - 更新备注

### AccessKey 管理

- `access_key.create_access_key(name, description="", expires_at=None, permissions=None, ip_whitelist=None) -> CreatedAccessKey` - 创建密钥（返回一次性 SecretKey）
- `access_key.list_access_keys(page=1, page_size=10, keyword="") -> dict` - 密钥列表
- `access_key.get_access_key(access_key_id) -> AccessKey` - 密钥详情
- `access_key.update_access_key(access_key_id, name, ...) -> AccessKey` - 更新配置
- `access_key.update_access_key_status(access_key_id, enabled) -> bool` - 启用/禁用
- `access_key.delete_access_key(access_key_id) -> bool` - 删除密钥
- `access_key.list_usage_logs(access_key_id=None, page=1, page_size=10) -> dict` - 使用日志

### 数据结构

```python
class SSLCertificate:
    def __init__(self, data):
        self.id = data.get('id')
        self.certificate_id = data.get('certificateId')
        self.domain = data.get('domain')
        self.status = data.get('status')
        self.expired_at = data.get('expiredAt')
        self.cert_crypto = data.get('certCrypto')
        self.cert_provider = data.get('certProvider')
        self.domain_type = data.get('domainType')
        self.cert_type = data.get('certType')
        self.remark = data.get('remark')
```

## 完整示例

查看 [examples/basic_usage.py](sslmanage_sdk/examples/basic_usage.py) 获取完整的使用示例。

运行示例：

```bash
# 设置环境变量
export SSLMANAGE_BASE_URL="https://your-ssl-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_your_access_key_id"
export SSLMANAGE_SECRET_KEY="sk_your_secret_key"

# 运行示例
python -m sslmanage_sdk.examples.basic_usage
```

## 错误处理

SDK提供了详细的异常信息：

```python
from sslmanage_sdk import Client
from sslmanage_sdk.exceptions import SSLManageException

try:
    client = Client("https://api.example.com", "ak_xxx", "sk_xxx")
    result = client.ssl.list_certificates()
except SSLManageException as e:
    print(f"API调用失败: {e}")
except Exception as e:
    print(f"未知错误: {e}")
```

### 异常类型

- `SSLManageException` - 基础异常类
- `AuthenticationError` - 认证错误（AccessKey 无效、签名错误或过期）
- `PermissionError` - 权限不足
- `ValidationError` - 参数验证错误
- `NetworkError` - 网络错误
- `APIError` - 业务错误，携带 `status_code`、`err_code`、`trace_id`

## 高级用法

### 自定义超时时间

```python
client = Client(
    base_url="https://api.example.com",
    access_key_id="ak_xxx",
    secret_key="sk_xxx",
    timeout=60  # 60秒超时
)
```

### 原始HTTP请求

```python
# 如果需要调用未封装的API
response = client.get("/api/v1/custom/endpoint", params={"key": "value"})
response = client.post("/api/v1/custom/endpoint", data={"key": "value"})
```

## 开发环境

### 安装开发依赖

```bash
pip install -e ".[dev]"
```

### 运行测试

```bash
pytest tests/
```

### 代码格式化

```bash
black sslmanage_sdk/
flake8 sslmanage_sdk/
```

## 贡献

欢迎提交Issue和Pull Request来改进这个SDK。

### 开发流程

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 许可证

MIT License

## 支持

如有问题，请提交Issue或联系技术支持。