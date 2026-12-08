# SSL管理系统 SDK 文档

## 📋 目录

- [简介](#简介)
- [支持的语言](#支持的语言)
- [安装](#安装)
- [快速开始](#快速开始)
- [认证](#认证)
- [功能模块](#功能模块)
  - [Agent管理](#agent管理)
  - [联系人管理](#联系人管理)
  - [域名和SSL证书管理](#域名和ssl证书管理)
  - [部署管理](#部署管理)
  - [监控管理](#监控管理)
- [错误处理](#错误处理)
- [完整示例](#完整示例)
- [API参考](#api参考)

## 简介

SSL管理系统 SDK 是一个多语言的客户端库，用于与SSL管理系统API进行交互。支持Agent管理、联系人管理、域名和SSL证书管理、部署任务、监控等完整功能。

### 主要特性

- 🔐 **AccessKey认证**: 使用HMAC-SHA256签名算法确保安全
- 📋 **完整API覆盖**: 涵盖所有主要功能模块
- 🚀 **易于使用**: 简洁的面向对象接口
- 🛡️ **异常处理**: 完善的错误处理机制
- 🌍 **多语言支持**: Python 和 Go

## 支持的语言

- **Python** - 完整功能支持
- **Go** - 完整功能支持

## 安装

### Python SDK

```bash
# 从本地安装
cd sdk/python
pip install .

# 安装依赖
pip install requests
```

### Go SDK

```bash
# 添加到你的 go.mod
go get github.com/dnsjia/sslmanage-sdk/go@v1.1.0
```

## 快速开始

### Python

```python
from sslmanage_sdk import Client

# 创建客户端
client = Client(
    base_url="http://localhost:38383",
    access_key_id="your_access_key_id",
    secret_key="your_secret_key"
)

# 测试连接
if client.test_connection():
    print("✓ 连接成功")
    
    # 获取SSL证书列表
    certificates = client.domain.list_ssl_certificates(page=1, page_size=10)
    print(f"证书总数: {certificates['total']}")
else:
    print("✗ 连接失败")
```

### Go

```go
package main

import (
    "fmt"
    "log"
    
    sslmanage "github.com/dnsjia/sslmanage-sdk/go"
)

func main() {
    // 创建客户端
    client := sslmanage.NewClient(
        "http://localhost:38383",
        "your_access_key_id",
        "your_secret_key",
    )
    
    // 测试连接
    if ok, err := client.TestConnection(); err != nil {
        log.Fatal(err)
    } else if ok {
        fmt.Println("✓ 连接成功")
        
        // 获取SSL证书列表
        certificates, err := client.ListSSLCertificates(1, 10, "")
        if err != nil {
            log.Fatal(err)
        }
        fmt.Printf("证书总数: %d\n", certificates.Total)
    }
}
```

## 认证

SDK使用AccessKey/SecretKey进行认证，采用HMAC-SHA256签名算法。

### 环境变量配置

```bash
export SSLMANAGE_BASE_URL="http://localhost:38383"
export SSLMANAGE_ACCESS_KEY_ID="your_access_key_id"
export SSLMANAGE_SECRET_KEY="your_secret_key"
```

## 功能模块

### Agent管理

Agent用于在远程服务器上执行SSL证书部署任务。

#### Python

```python
# 创建Agent
response = client.agent.create_agent(
    name="生产服务器",
    os_type="linux",
    remark="Ubuntu 20.04"
)
print(f"安装脚本: {response['installScript']}")

# 获取Agent列表
agents = client.agent.list_agents(page=1, page_size=10)

# 更新Agent
client.agent.update_agent(agent_id=1, name="新名称")

# 删除Agent
client.agent.delete_agent(agent_id=1)

# 发现宿主机 Web 站点 / IIS 绑定 / K8s Secret 与获取 K8s 清单
sites = client.agent.discover_sites(agent_id=1)
bindings = client.agent.discover_iis_bindings(agent_id=1)
secrets = client.agent.discover_k8s_secrets(agent_id=1, namespace="prod")
manifest = client.agent.get_k8s_manifest(agent_id=1, namespace="sslmanage", cluster_role=True)
```

#### Go

```go
// 创建Agent
req := &sslmanage.CreateAgentRequest{
    Name:   "生产服务器",
    OSType: "linux",
    Remark: "Ubuntu 20.04",
}
response, err := client.CreateAgent(req)

// 获取Agent列表
agents, err := client.ListAgents(1, 10, "")

// 更新Agent
updateReq := &sslmanage.UpdateAgentRequest{
    ID:     1,
    Name:   "新名称",
    Remark: "更新的备注",
}
err = client.UpdateAgent(updateReq)

// 删除Agent
err = client.DeleteAgent(1)

// 发现宿主机 Web 站点 / IIS 绑定 / K8s Secret 与获取 K8s 清单
sites, err := client.DiscoverAgentSites(1)
bindings, err := client.DiscoverAgentIISBindings(1)
k8sSecrets, err := client.DiscoverAgentK8sSecrets(1, "prod", 0)
manifest, err := client.GetAgentK8sManifest(&sslmanage.GetK8sManifestRequest{
    AgentID:   1,
    Namespace: "sslmanage",
})
```

### 联系人管理

管理告警通知的联系人和联系人组。

#### Python

```python
# 创建联系人
contact = client.contact.create_contact(
    name="张三",
    email="zhangsan@example.com",
    phone="13800138000",
    webhook_url="https://hooks.slack.com/..."
)

# 获取联系人列表
contacts = client.contact.list_contacts(page=1, page_size=10)

# 创建联系人组
group = client.contact.create_contact_group(
    name="运维团队",
    contact_ids=[1, 2, 3],
    describe="负责SSL证书监控"
)

# 获取联系人组列表
groups = client.contact.list_contact_groups()
```

#### Go

```go
// 创建联系人
contactReq := &sslmanage.CreateContactRequest{
    Name:       "张三",
    Email:      "zhangsan@example.com",
    Phone:      "13800138000",
    WebhookURL: "https://hooks.slack.com/...",
}
contact, err := client.CreateContact(contactReq)

// 创建联系人组
groupReq := &sslmanage.CreateContactGroupRequest{
    Name:       "运维团队",
    ContactIDs: []int{1, 2, 3},
    Describe:   "负责SSL证书监控",
}
group, err := client.CreateContactGroup(groupReq)
```

### 域名和SSL证书管理

支持 20 家 DNS 服务商（`aliyun`、`tencent`、`huawei`、`volcano`、`aws`、`azure`、`gcp`、`oracle`、`cloudns`、`cloudflare`、`desec`、`godaddy`、`gname`、`gandi`、`digitalocean`、`linode`、`namecom`、`baidu`、`ctyun`、`dnsla`），Go SDK 可通过 `sslmanage.SupportedDNSProviders` 引用。

#### Python

```python
# 创建域名提供商
client.domain.create_provider(
    name="阿里云DNS",
    provider="aliyun",
    access_key="your_aliyun_access_key",
    secret_key="your_aliyun_secret_key"
)

# 创建SSL证书
client.ssl.create_certificate(
    domain=["example.com", "www.example.com"],
    dns_provider_id=1,
    email="admin@example.com",
    cert_crypto="RSA",
    cert_provider="letsencrypt",
    remark="生产环境证书"
)

# 导入已有 PEM 证书
client.ssl.import_certificate(
    certificate=cert_pem,
    private_key=key_pem,
    issuer_certificate=chain_pem,
    remark="外部导入证书"
)

# 获取证书签发厂商与过滤查询证书列表
providers = client.ssl.list_certificate_providers()
certificates = client.ssl.list_certificates(page=1, page_size=10, status="expiring", expiring_days=30)

# 下载证书
cert_data = client.ssl.download_certificate(
    certificate_id=1,
    web_server="nginx"
)

# 保存证书到文件
client.ssl.save_certificate(
    certificate_id=1,
    file_path="example.com.zip",
    web_server="nginx"
)
```

#### Go

```go
// 创建域名提供商
providerReq := &sslmanage.CreateDomainProviderRequest{
    Name:      "阿里云DNS",
    Provider:  sslmanage.DNSProviderAliyun,
    AccessKey: "your_aliyun_access_key",
    SecretKey: "your_aliyun_secret_key",
}
err := client.CreateDomainProvider(providerReq)

// 创建SSL证书
certReq := &sslmanage.CreateSSLCertificateRequest{
    Domain:        []string{"example.com", "www.example.com"},
    DnsProviderID: 1,
    Email:         "admin@example.com",
    CertCrypto:    "RSA",
    CertProvider:  "letsencrypt",
    Remark:        "生产环境证书",
}
err = client.CreateSSLCertificate(certReq)

// 过滤查询、导入证书、获取签发厂商、重试部署通知
certs, err := client.ListSSLCertificatesWithFilter(1, 10, "", "expiring", 30)
err = client.ImportSSLCertificate(&sslmanage.ImportSSLCertificateRequest{
    Certificate: certPEM,
    PrivateKey:  keyPEM,
    Remark:      "外部导入证书",
})
providers, err := client.GetCertificateProviders()
err = client.RetryDeployNotification(1)
```

### 部署管理

管理SSL证书到统一云产品及虚拟机（含站点发现定位、首次启用 HTTPS、Windows IIS 绑定、Kubernetes TLS Secret）的部署任务。

#### Python

```python
# 创建虚拟机部署任务（支持 IIS / K8s / 站点发现 / 首次启用 HTTPS 扩展字段）
client.deploy.create_vm_deploy_task(
    domain_id=1,
    task_name="部署到生产服务器",
    private_key_path="/etc/ssl/private/server.key",
    cert_path="/etc/ssl/certs/server.crt",
    cert_chain_path="/etc/ssl/certs/ca-bundle.crt",
    command="systemctl reload nginx",
    agent_id=1,
    web_server="nginx",
    config_path="/etc/nginx/conf.d/app.conf",
    enable_initial_https=True,
    initial_http_port=80,
    initial_https_port=443,
)

# 获取VM部署任务列表
tasks = client.deploy.list_vm_deploy_tasks(page=1, page_size=10)

# 统一云产品部署任务：创建、查询、更新、重试与事件查看
created = client.deploy.create_cloud_task(
    cert_id=1,
    product="alb",
    provider="aliyun",
    region_id="cn-hangzhou",
    task_name="ALB生产部署",
    secret_id=1,
    resource_id="alb-123456",
    listener_port=443,
)
cloud_tasks = client.deploy.list_cloud_tasks(page=1, page_size=10, product="alb")
client.deploy.update_cloud_task(created["taskId"], taskName="ALB生产部署-更新")
client.deploy.retry_task(created["taskId"], "alb")
events = client.deploy.list_deploy_events(created["taskId"])
```

#### Go

```go
// 创建虚拟机部署任务（含站点发现/IIS/K8s Secret 扩展字段）
deployReq := &sslmanage.CreateVMDeployTaskRequest{
    DomainID:       1,
    TaskName:       "部署到生产服务器",
    WebServer:      "nginx",
    ConfigPath:     "/etc/nginx/conf.d/app.conf",
    PrivateKeyPath: "/etc/ssl/private/server.key",
    CertPath:       "/etc/ssl/certs/server.crt",
    CertChainPath:  "/etc/ssl/certs/ca-bundle.crt",
    Command:        "systemctl reload nginx",
    AgentID:        1,
}
err := client.CreateVMDeployTask(deployReq)

// 统一云产品部署任务：创建、查询、更新、重试与事件查看
created, err := client.CreateCloudDeployTask(&sslmanage.CreateCloudDeployTaskRequest{
    CertID:       1,
    Product:      "alb",
    Provider:     "aliyun",
    RegionID:     "cn-hangzhou",
    TaskName:     "ALB生产部署",
    SecretID:     1,
    ResourceID:   "alb-123456",
    ListenerPort: 443,
})
cloudTasks, err := client.ListCloudDeployTasks(1, 10, "", "alb", "", "")
events, err := client.GetDeployEvents(created.TaskID)
retryRes, err := client.RetryDeployTask(created.TaskID, "alb")
```

### 监控管理

监控域名和SSL证书状态，配置告警。

#### Python

```python
# 创建域名监控
client.monitor.create_domain_monitor(
    domain="example.com",
    contacts=[1, 2],  # 联系人ID列表
    port=443,
    alert_methods=["email", "webhook"],
    alert_content=["ssl_expire", "ssl_invalid"],
    enable_monitor=True,
    remark="生产环境监控"
)

# 获取监控列表
monitors = client.monitor.list_domain_monitors(page=1, page_size=10)

# 获取告警列表
alerts = client.monitor.list_alerts(page=1, page_size=10)
```

#### Go

```go
// 创建域名监控
monitorReq := &sslmanage.CreateDomainMonitorRequest{
    Domain:        "example.com",
    Contacts:      []int{1, 2},
    Port:          443,
    AlertMethods:  []string{"email", "webhook"},
    AlertContent:  []string{"ssl_expire", "ssl_invalid"},
    EnableMonitor: true,
    Remark:        "生产环境监控",
}
err := client.CreateDomainMonitor(monitorReq)
```

## 错误处理

### Python

```python
from sslmanage_sdk import (
    Client, 
    SSLManageException, 
    AuthenticationError,
    PermissionError,
    ValidationError,
    NetworkError
)

try:
    client = Client(base_url="...", access_key_id="...", secret_key="...")
    certificates = client.domain.list_ssl_certificates()
    
except AuthenticationError as e:
    print(f"认证失败: {e}")
except PermissionError as e:
    print(f"权限不足: {e}")
except ValidationError as e:
    print(f"参数验证错误: {e}")
except NetworkError as e:
    print(f"网络错误: {e}")
except SSLManageException as e:
    print(f"SDK错误: {e}")
```

### Go

```go
if err != nil {
    switch {
    case strings.Contains(err.Error(), "authentication"):
        fmt.Printf("认证失败: %v\n", err)
    case strings.Contains(err.Error(), "permission"):
        fmt.Printf("权限不足: %v\n", err)
    default:
        fmt.Printf("操作失败: %v\n", err)
    }
}
```

## 完整示例

### 自动化SSL证书管理脚本

#### Python

```python
#!/usr/bin/env python3
"""
SSL证书自动化管理脚本
功能: 检查即将过期的证书并自动续期部署
"""

import os
from datetime import datetime, timedelta
from sslmanage_sdk import Client, SSLManageException

def main():
    # 初始化客户端
    client = Client(
        base_url=os.getenv("SSLMANAGE_BASE_URL"),
        access_key_id=os.getenv("SSLMANAGE_ACCESS_KEY_ID"),
        secret_key=os.getenv("SSLMANAGE_SECRET_KEY")
    )
    
    try:
        # 1. 获取所有SSL证书
        certificates = client.domain.list_ssl_certificates(page=1, page_size=100)
        print(f"检查 {certificates['total']} 个SSL证书...")
        
        # 2. 检查即将过期的证书（30天内）
        expiring_certs = []
        for cert in certificates.get('certificates', []):
            # 这里需要根据实际的过期时间字段进行判断
            if cert.status == 'expiring' or 'expire' in cert.status.lower():
                expiring_certs.append(cert)
        
        print(f"发现 {len(expiring_certs)} 个即将过期的证书")
        
        # 3. 为即将过期的证书创建续期任务
        for cert in expiring_certs:
            print(f"处理证书: {cert.domain}")
            
            # 创建新证书申请
            client.domain.create_ssl_certificate(
                domain=cert.domain if isinstance(cert.domain, list) else [cert.domain],
                dns_provider_id=cert.dns_provider_id,
                email=cert.email,
                remark=f"自动续期-{datetime.now().strftime('%Y%m%d')}"
            )
            
            print(f"✓ 证书 {cert.domain} 续期申请已提交")
        
        # 4. 设置监控
        for cert in certificates.get('certificates', [])[:5]:  # 为前5个证书设置监控
            try:
                domain = cert.domain[0] if isinstance(cert.domain, list) else cert.domain
                client.monitor.create_domain_monitor(
                    domain=domain,
                    contacts=[1],  # 假设联系人ID为1
                    port=443,
                    alert_methods=["email"],
                    alert_content=["ssl_expire"],
                    enable_monitor=True,
                    remark="自动监控设置"
                )
                print(f"✓ 为 {domain} 设置监控")
            except SSLManageException:
                pass  # 监控可能已存在
        
        print("🎉 自动化任务完成！")
        
    except SSLManageException as e:
        print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    main()
```

#### Go

```go
package main

import (
    "fmt"
    "log"
    "os"
    "time"
    
    sslmanage "github.com/dnsjia/sslmanage-sdk/go"
)

func main() {
    // 初始化客户端
    client := sslmanage.NewClient(
        os.Getenv("SSLMANAGE_BASE_URL"),
        os.Getenv("SSLMANAGE_ACCESS_KEY_ID"),
        os.Getenv("SSLMANAGE_SECRET_KEY"),
    )
    
    // 获取SSL证书列表
    certificates, err := client.ListSSLCertificates(1, 100, "")
    if err != nil {
        log.Fatalf("获取证书列表失败: %v", err)
    }
    
    fmt.Printf("检查 %d 个SSL证书...\n", certificates.Total)
    
    // 处理即将过期的证书
    for _, cert := range certificates.List {
        if cert.Status == "expiring" {
            fmt.Printf("处理即将过期的证书: %v\n", cert.Domain)
            
            // 创建续期申请
            renewReq := &sslmanage.CreateSSLCertificateRequest{
                Domain:        cert.Domain,
                DNSProviderID: cert.DNSProviderID,
                Email:         cert.Email,
                Remark:        fmt.Sprintf("自动续期-%s", time.Now().Format("20060102")),
            }
            
            if err := client.CreateSSLCertificate(renewReq); err != nil {
                log.Printf("续期失败 %v: %v", cert.Domain, err)
            } else {
                fmt.Printf("✓ 证书 %v 续期申请已提交\n", cert.Domain)
            }
        }
    }
    
    fmt.Println("🎉 自动化任务完成！")
}
```

## API参考

### 通用响应格式

所有API都返回统一的响应格式：

```json
{
  "errCode": 0,
  "errMsg": "",
  "msg": "操作成功",
  "data": {},
  "traceId": "uuid"
}
```

### 分页格式

列表API都支持分页：

```json
{
  "list": [],
  "total": 100,
  "page": 1,
  "pageSize": 10
}
```

### Agent管理 API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/agent` | 创建Agent |
| GET | `/api/v1/agent` | 获取Agent列表 |
| PUT | `/api/v1/agent` | 更新Agent |
| DELETE | `/api/v1/agent` | 删除Agent |
| GET | `/api/v1/agent/:id/sites` | 发现宿主机 Web 站点 |
| GET | `/api/v1/agent/:id/iis-bindings` | 发现 Windows IIS HTTPS/SNI 绑定 |
| GET | `/api/v1/agent/:id/k8s-secrets` | 发现 Kubernetes TLS Secret |
| GET | `/api/v1/agent/k8s-manifest` | 获取 Kubernetes Agent 部署清单 |

### 联系人管理 API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/contact` | 创建联系人 |
| GET | `/api/v1/contact` | 获取联系人列表 |
| PUT | `/api/v1/contact` | 更新联系人 |
| DELETE | `/api/v1/contact` | 删除联系人 |
| POST | `/api/v1/contact/group` | 创建联系人组 |
| GET | `/api/v1/contact/groups` | 获取联系人组列表 |
| GET | `/api/v1/contact/group/:id` | 获取联系人组详情 |
| PUT | `/api/v1/contact/group` | 更新联系人组 |
| DELETE | `/api/v1/contact/group` | 删除联系人组 |

### 域名和SSL证书管理 API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/domain/provider` | 创建域名提供商 |
| GET | `/api/v1/domain/providers` | 获取域名提供商列表 |
| PUT | `/api/v1/domain/provider/:id` | 更新域名提供商 |
| DELETE | `/api/v1/domain/provider` | 删除域名提供商 |
| POST | `/api/v1/domain/ssl/certificate` | 创建SSL证书 |
| POST | `/api/v1/domain/ssl/certificate/import` | 导入已有PEM证书与私钥 |
| GET | `/api/v1/domain/ssl/certificate/providers` | 获取可用证书签发厂商 |
| GET | `/api/v1/domain/ssl/certificates` | 获取SSL证书列表（支持 `status` / `expiringDays`） |
| POST | `/api/v1/domain/ssl/certificate/deployment-notification/retry` | 重试证书自动部署通知 |
| POST | `/api/v1/domain/ssl/certificate/challenge` | 获取证书验证信息 |
| POST | `/api/v1/domain/ssl/certificate/dnsVerify` | 验证DNS记录 |
| GET | `/api/v1/domain/ssl/certificate/download` | 下载证书 |
| DELETE | `/api/v1/domain/ssl/certificate` | 删除证书 |
| GET | `/api/v1/domain/ssl/active/certificates` | 获取活跃证书 |

### 部署管理 API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/deploy/vm` | 创建VM部署任务（支持站点发现/IIS/K8s扩展字段） |
| GET | `/api/v1/deploy/vm` | 获取VM部署任务列表 |
| PUT | `/api/v1/deploy/vm/:id` | 更新VM部署任务 |
| DELETE | `/api/v1/deploy/vm` | 删除VM部署任务 |
| GET | `/api/v1/deploy/multi/cloud` | 获取多云凭证列表 |
| POST | `/api/v1/deploy/multi/cloud` | 创建多云凭证 |
| PUT | `/api/v1/deploy/multi/cloud/:id` | 更新多云凭证 |
| DELETE | `/api/v1/deploy/multi/cloud` | 删除多云凭证 |
| POST | `/api/v1/deploy/multi/cloud/regions` | 获取云厂商地域列表 |
| POST | `/api/v1/deploy/multi/cloud/resource` | 获取云资源列表 |
| POST | `/api/v1/deploy/multi/cloud/task` | 创建统一云产品部署任务 |
| GET | `/api/v1/deploy/multi/cloud/tasks` | 分页获取统一云产品部署任务 |
| PUT | `/api/v1/deploy/multi/cloud/task/:taskId` | 更新统一云产品部署任务 |
| PUT | `/api/v1/deploy/multi/cloud/task/status` | 启用/暂停云产品部署任务 |
| PUT | `/api/v1/deploy/multi/cloud/task/name` | 更新云产品部署任务名称 |
| DELETE | `/api/v1/deploy/multi/cloud/task` | 删除云产品部署任务 |
| GET | `/api/v1/deploy/events/:taskId` | 获取部署任务事件列表 |
| POST | `/api/v1/deploy/retry` | 重试部署任务（云产品或VM） |

### 监控管理 API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/monitor/domain` | 创建域名监控 |
| GET | `/api/v1/monitor/domains` | 获取域名监控列表 |
| PUT | `/api/v1/monitor/domain` | 更新域名监控 |
| PUT | `/api/v1/monitor/domain/status` | 更新监控状态 |
| DELETE | `/api/v1/monitor/domain` | 删除域名监控 |
| GET | `/api/v1/monitor/domain/alerts` | 获取告警列表 |

---

## 许可证

MIT License

## 支持

如有问题，请提交 [Issue](https://github.com/dnsjia/sslmanage-sdk/issues) 或联系技术支持。