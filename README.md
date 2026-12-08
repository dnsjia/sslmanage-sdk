# SSLManage SDK

SSLManage 官方多语言 SDK 仓库，提供轻量级客户端（HMAC-SHA256 AccessKey 签名认证）用于证书管理、DNS 服务商授权、云产品与服务器/K8s 部署以及域名监控。

## 仓库结构

```text
sslmanage-sdk/
├── go/           # Go SDK (module: github.com/dnsjia/sslmanage-sdk/go, tag: go/vX.Y.Z)
├── python/       # Python SDK (pip install -e ./python, tag: python/vX.Y.Z)
├── docs/         # 完整接入指南与 API 参考
├── CHANGELOG.md
└── LICENSE
```

## 快速安装

### Go SDK

```bash
go get github.com/dnsjia/sslmanage-sdk/go@v1.1.0
```

```go
import sslmanage "github.com/dnsjia/sslmanage-sdk/go"

client := sslmanage.NewClient("https://ssl.dnsjia.com", "your-access-key", "your-secret-key")
```

### Python SDK

```bash
pip install "git+https://github.com/dnsjia/sslmanage-sdk.git@python/v1.1.0#subdirectory=python"
```

```python
from sslmanage_sdk import Client

client = Client("https://ssl.dnsjia.com", "your-access-key", "your-secret-key")
```

## 文档与测试

- 完整文档：[docs/SDK_README.md](docs/SDK_README.md)、[docs/SDK_DOCUMENTATION.md](docs/SDK_DOCUMENTATION.md)
- Go 单测：`cd go && go test -race ./...`
- Python 单测：`cd python && python3 -m unittest discover -s tests -v`
