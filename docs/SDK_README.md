# SSL管理系统 SDK

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Go](https://img.shields.io/badge/Go-1.19+-blue.svg)](https://golang.org)
[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://python.org)

SSL管理系统的官方SDK集合，提供多种编程语言的API调用支持。

## 🚀 快速开始

### Go SDK

```bash
go get github.com/dnsjia/sslmanage-sdk/go@v1.1.0
```

```go
package main

import (
    "fmt"
    "log"
    "github.com/dnsjia/sslmanage-sdk/go"
)

func main() {
    client := sslmanage.NewClient(
        "https://your-ssl-api.com",
        "ak_your_access_key_id",
        "sk_your_secret_key",
    )
    
    if err := client.TestConnection(); err != nil {
        log.Fatal(err)
    }
    
    certs, err := client.ListSSLCertificates(1, 10, "")
    if err != nil {
        log.Fatal(err)
    }
    
    fmt.Printf("找到 %d 个证书\n", certs.Total)
}
```

### Python SDK

```bash
pip install sslmanage-sdk
```

```python
from sslmanage_sdk import Client

client = Client(
    base_url="https://your-ssl-api.com",
    access_key_id="ak_your_access_key_id",
    secret_key="sk_your_secret_key"
)

if client.test_connection():
    result = client.ssl.list_certificates(page=1, page_size=10)
    print(f"找到 {result['total']} 个证书")
```

## 📦 SDK 支持

| 语言 | 状态 | 版本 | 文档 |
|------|------|------|------|
| Go | ✅ 稳定 | 1.1.0 | [文档](sdk/go/sslmanage-sdk/README.md) |
| Python | ✅ 稳定 | 1.1.0 | [文档](sdk/python/README.md) |

## 🏗️ 仓库结构

```
sslmanage-sdk/
├── README.md                    # 主README
├── LICENSE                      # MIT许可证
├── sdk/
│   ├── go/
│   │   └── sslmanage-sdk/       # Go SDK
│   │       ├── README.md
│   │       ├── go.mod
│   │       ├── client.go
│   │       ├── domain.go
│   │       ├── deploy.go
│   │       ├── agent.go
│   │       ├── monitor.go
│   │       ├── contact.go
│   │       ├── access_key.go
│   │       └── examples/
│   └── python/
│       ├── README.md
│       ├── setup.py
│       ├── requirements.txt
│       └── sslmanage_sdk/       # Python SDK
│           ├── __init__.py
│           ├── client.py
│           ├── domain.py
│           ├── ssl.py
│           ├── deploy.py
│           ├── agent.py
│           ├── monitor.py
│           ├── contact.py
│           ├── access_key.py
│           ├── exceptions.py
│           └── examples/
└── docs/                        # 文档
    ├── API.md
    └── AUTHENTICATION.md
```

## 🔐 认证方式

所有SDK都使用AccessKey认证方式：

1. **获取AccessKey**: 在SSL管理系统中创建AccessKey和SecretKey
2. **设置认证头**: SDK自动处理HMAC-SHA256签名认证
3. **权限控制**: 支持细粒度的资源和操作权限配置

### 环境变量配置（推荐）

```bash
export SSLMANAGE_BASE_URL="https://your-ssl-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_your_access_key_id"
export SSLMANAGE_SECRET_KEY="sk_your_secret_key"
```

## 📋 功能特性

### ✅ 已支持功能

- **SSL证书与域名管理**
  - 支持 20 家 DNS 服务商（阿里云、腾讯云、华为云、火山引擎、AWS Route53、Azure DNS、GCP Cloud DNS、Oracle Cloud、ClouDNS、Cloudflare、deSEC、GoDaddy、Gname、Gandi、DigitalOcean、Linode、Name.com、百度云、天翼云、DNSLA）
  - 证书申请、已有 PEM 证书导入、签发厂商列表查询、手动续签与部署通知重试
  - 证书列表查询（分页、关键词、状态 `status` 与即将过期天数 `expiringDays` 过滤）
  - 证书详情获取、操作日志、续签状态与部署详情查询
  - 证书文件下载（支持多种 Web 服务器格式）与活跃证书查询

- **统一云产品与 VM/IIS/K8s 部署管理**
  - 统一云产品部署任务 CRUD、启停、改名、重试与部署事件查询（`/api/v1/deploy/multi/cloud/task*`、`/api/v1/deploy/retry`、`/api/v1/deploy/events/:taskId`）
  - 多云凭证与地域、云资源查询
  - 虚拟机部署任务管理，支持站点发现定位字段（`webServer`、`binaryPath`、`configPath`、`workingDir`、`serviceName`）、首次启用 HTTPS（`enableInitialHttps`、`initialHttpPort`、`initialHttpsPort`）、共享站点确认（`confirmedSharedSites`、`sharedSiteDomains`）、Windows IIS 绑定（`iisSiteName`、`iisBindingInformation`、`iisExpectedThumbprint`）与 Kubernetes TLS Secret（`k8sNamespace`、`k8sSecretName`、`k8sSni`、`k8sCredentialId`、`k8sExpectedFingerprint`）

- **Agent 与发现能力**
  - Agent 生命周期管理
  - 宿主机 Web 站点发现（`/:id/sites`）、Windows IIS 绑定发现（`/:id/iis-bindings`）、Kubernetes TLS Secret 发现（`/:id/k8s-secrets`）与 K8s Agent 部署清单生成（`/api/v1/agent/k8s-manifest`）

- **监控告警、联系人与 AccessKey 管理**
  - 域名/证书监控与告警列表查询
  - 联系人与联系人组管理
  - AccessKey 管理与调用统计

- **认证与安全**
  - HMAC-SHA256 签名认证
  - 时间戳防重放攻击
  - IP 白名单限制
  - 细粒度权限控制

## 🛠️ 安装和使用

### Go SDK

```bash
# 安装
go get github.com/dnsjia/sslmanage-sdk/go@v1.1.0

# 使用
import "github.com/dnsjia/sslmanage-sdk/go"
```

详细文档：[Go SDK README](sdk/go/sslmanage-sdk/README.md)

### Python SDK

```bash
# 从PyPI安装
pip install sslmanage-sdk

# 从源码安装
git clone https://github.com/dnsjia/sslmanage-sdk.git
cd sslmanage-sdk/sdk/python
pip install -e .
```

详细文档：[Python SDK README](sdk/python/README.md)

## 📖 示例代码

### Go 示例

```bash
cd sdk/go/sslmanage-sdk/examples
export SSLMANAGE_BASE_URL="https://your-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_xxx"
export SSLMANAGE_SECRET_KEY="sk_xxx"
go run main.go
```

### Python 示例

```bash
cd sdk/python
export SSLMANAGE_BASE_URL="https://your-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_xxx"
export SSLMANAGE_SECRET_KEY="sk_xxx"
python -m sslmanage_sdk.examples.basic_usage
```

## 🤝 贡献指南

我们欢迎社区贡献！

### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/dnsjia/sslmanage-sdk.git
cd sslmanage-sdk

# Go开发环境
cd sdk/go/sslmanage-sdk
go mod tidy

# Python开发环境
cd sdk/python
pip install -e ".[dev]"
```

### 提交流程

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

### 代码规范

- **Go**: 遵循 `gofmt` 和 `golint` 规范
- **Python**: 遵循 PEP8，使用 `black` 格式化

## 📝 版本历史

### v1.1.0

- ✅ 统一云产品部署任务接口（`/api/v1/deploy/multi/cloud/task*`、重试、事件）
- ✅ VM 部署任务扩展：站点发现定位、首次启用 HTTPS、IIS 绑定与 Kubernetes TLS Secret 字段
- ✅ Agent 宿主机站点发现、IIS 绑定发现、K8s Secret 发现与 K8s 部署清单获取
- ✅ SSL 证书导入、签发厂商列表、部署通知重试与 `status`/`expiringDays` 过滤
- ✅ 20 家 DNS 服务商常量与列表支持

### v1.0.0 (2024-01-XX)

- ✅ Go SDK 初始版本
- ✅ Python SDK 初始版本
- ✅ SSL证书管理功能
- ✅ 完整的认证机制
- ✅ 文档和示例

## 🐛 问题反馈

如果您遇到问题或有功能建议，请：

1. 查看 [Issues](https://github.com/dnsjia/sslmanage-sdk/issues)
2. 创建新的Issue并提供详细信息
3. 或通过邮件联系技术支持

## 📄 许可证

本项目采用 [MIT License](LICENSE) 许可证。

## 🔗 相关链接

- [SSL管理系统官网](https://your-ssl-site.com)
- [API文档](docs/API.md)
- [认证说明](docs/AUTHENTICATION.md)
- [更新日志](CHANGELOG.md)

---

**注意**: 请确保在生产环境中安全存储您的AccessKey和SecretKey，不要将其提交到代码仓库中。