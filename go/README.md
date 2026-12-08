# SSL管理系统 Go SDK

SSL管理系统的官方 Go SDK，覆盖证书、域名服务商、Agent、联系人、部署、监控与 AccessKey 管理。

## 安装

```bash
go get github.com/dnsjia/sslmanage-sdk/go@v1.1.0
```

## 快速开始

```go
package main

import (
    "fmt"
    "log"

    sslmanage "github.com/dnsjia/sslmanage-sdk/go"
)

func main() {
    client := sslmanage.NewClient(
        "https://your-ssl-api.com", // API基础URL
        "ak_your_access_key_id",    // AccessKey ID
        "sk_your_secret_key",       // Secret Key
    )

    if err := client.TestConnection(); err != nil {
        log.Fatalf("连接失败: %v", err)
    }
    fmt.Println("连接成功!")
}
```

## SSL证书管理

```go
// 获取证书列表
certList, err := client.ListSSLCertificates(1, 10, "")
if err != nil {
    log.Fatalf("获取证书列表失败: %v", err)
}

fmt.Printf("证书总数: %d，即将过期: %d\n", certList.Total, certList.Stats.Expiring)
for _, cert := range certList.Items {
    fmt.Printf("- %s (ID: %d, 状态: %s, 到期: %s)\n", cert.Domain, cert.ID, cert.Status, cert.ExpiredAt)
}

// 证书详情（含证书内容与部署数）
detail, err := client.GetSSLCertificate(123)

// 获取下载地址并自行下载
url, err := client.GetSSLCertificateDownloadURL(123, "nginx")

// 手动续签
err = client.ManualRenewSSLCertificate(123)
status, err := client.GetSSLCertificateRenewStatus(123)

// 部署详情
deployments, err := client.GetSSLCertificateDeployments(123)

// 更新备注
err = client.UpdateCertificateRemark(123, "生产环境主域名")
```

## AccessKey 管理

```go
// 创建 AccessKey：SecretKey 仅在创建响应中返回一次
created, err := client.CreateAccessKey(&sslmanage.CreateAccessKeyRequest{
    Name:        "ci-readonly",
    Description: "CI 流水线只读密钥",
    Permissions: []sslmanage.AccessKeyPermission{
        {Resource: "ssl", Actions: []string{"read"}},
    },
    IPWhitelist: []string{"10.0.0.0/8"},
})
fmt.Println(created.AccessKeyID, created.SecretKey)

// 列表 / 详情
keys, err := client.ListAccessKeys(1, 10, "")
key, err := client.GetAccessKey(created.AccessKeyID)

// 更新配置（PUT 为全量替换，需传完整的 name/permissions/ipWhitelist）
_, err = client.UpdateAccessKey(created.AccessKeyID, &sslmanage.UpdateAccessKeyRequest{
    Name:        "ci-readonly",
    Permissions: []sslmanage.AccessKeyPermission{{Resource: "ssl", Actions: []string{"read", "create"}}},
    IPWhitelist: []string{"10.0.0.0/8"},
})

// 启用/禁用、删除
err = client.UpdateAccessKeyStatus(created.AccessKeyID, false)
err = client.DeleteAccessKey(created.AccessKeyID)

// 使用日志
logs, err := client.GetAccessKeyLogs(created.AccessKeyID, 1, 10)
```

## 环境变量配置

```bash
export SSLMANAGE_BASE_URL="https://your-ssl-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_your_access_key_id"
export SSLMANAGE_SECRET_KEY="sk_your_secret_key"
```

```go
client := sslmanage.NewClient(
    os.Getenv("SSLMANAGE_BASE_URL"),
    os.Getenv("SSLMANAGE_ACCESS_KEY_ID"),
    os.Getenv("SSLMANAGE_SECRET_KEY"),
)
```

## API 文档

### 客户端方法

- `NewClient(baseURL, accessKeyID, secretKey string) *Client` - 创建客户端
- `TestConnection() error` - 测试连接
- `IsUnauthorized(err error) bool` - 判断是否为认证/权限错误

### SSL证书

- `ListSSLCertificates(page, pageSize int, keyword string) (*SSLCertificateListResponse, error)`
- `GetSSLCertificate(certificateID int) (*CertificateDetail, error)`
- `CreateSSLCertificate(req *CreateSSLCertificateRequest) error`
- `DeleteSSLCertificate(certificateID int) error`
- `GetSSLCertificateDownloadURL(certificateID int, webServer string) (string, error)`
- `ListActiveSSLCertificates() ([]SSLCertificate, error)`
- `GetSSLCertificateChallenge(domain string) (map[string]interface{}, error)`
- `VerifySSLCertificateDNS(domain, dig string) error`
- `GetSSLCertificateLogs(domain string, page, pageSize int) (*CertificateLogListResponse, error)`
- `ManualRenewSSLCertificate(certificateID int) error`
- `GetSSLCertificateRenewStatus(certificateID int) (*RenewStatus, error)`
- `GetSSLCertificateDeployments(certificateID int) ([]DeploymentSummary, error)`
- `UpdateCertificateRemark(certificateID int, remark string) error`

### 域名服务商

- `CreateDomainProvider(req *CreateDomainProviderRequest) error`
- `ListDomainProviders(page, pageSize int, keyword string) (*DomainProviderListResponse, error)`
- `UpdateDomainProvider(id int, req *CreateDomainProviderRequest) error`
- `DeleteDomainProviders(ids []int) error`

### AccessKey

- `CreateAccessKey(req *CreateAccessKeyRequest) (*AccessKeyWithSecret, error)`
- `ListAccessKeys(page, pageSize int, keyword string) (*AccessKeyListResponse, error)`
- `GetAccessKey(accessKeyID string) (*AccessKey, error)`
- `UpdateAccessKey(accessKeyID string, req *UpdateAccessKeyRequest) (*AccessKey, error)`
- `UpdateAccessKeyStatus(accessKeyID string, enabled bool) error`
- `DeleteAccessKey(accessKeyID string) error`
- `GetAccessKeyLogs(accessKeyID string, page, pageSize int) (*AccessKeyUsageLogListResponse, error)`
- `GetUserAccessKeyLogs(page, pageSize int) (*AccessKeyUsageLogListResponse, error)`

其他模块：`ListAgents`、`ListContacts`、`ListContactGroups`、`ListVMDeployTasks`、`ListDomainMonitors`、`ListAlerts` 等，详见 [examples/main.go](examples/main.go)。

### 数据结构

```go
type SSLCertificate struct {
    ID            int    `json:"id"`
    CertificateId string `json:"certificateId"`
    Domain        string `json:"domain"`
    Status        string `json:"status"`
    ExpiredAt     string `json:"expiredAt"`
    CertCrypto    string `json:"certCrypto"`
    CertProvider  string `json:"certProvider"`
    DomainType    string `json:"domainType"`
    CertType      string `json:"certType"`
    Remark        string `json:"remark"`
    CreatedAt     string `json:"createdAt"`
    UpdatedAt     string `json:"updatedAt"`
}

type SSLCertificateListResponse struct {
    Items    []SSLCertificate `json:"items"`
    Total    int64            `json:"total"`
    Page     int              `json:"page"`
    PageSize int              `json:"pageSize"`
    Stats    CertificateStats `json:"stats"`
}
```

## 完整示例

```bash
export SSLMANAGE_BASE_URL="https://your-ssl-api.com"
export SSLMANAGE_ACCESS_KEY_ID="ak_your_access_key_id"
export SSLMANAGE_SECRET_KEY="sk_your_secret_key"

cd examples
go run main.go
```

## 错误处理

HTTP 非 2xx、业务 `errCode` 非 0 都会返回 error。`*sslmanage.APIError` 携带 HTTP 状态码、业务错误码与 TraceID：

```go
_, err := client.ListSSLCertificates(1, 10, "")
if err != nil {
    if sslmanage.IsUnauthorized(err) {
        log.Printf("AccessKey 无效或权限不足: %v", err)
        return
    }
    log.Printf("API调用失败: %v", err)
}
```

## 贡献

欢迎提交 Issue 和 Pull Request。

## 许可证

MIT License
