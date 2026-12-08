# Changelog

## go/v1.1.0 & python/v1.1.0 (2026-12-08)

- 整理仓库为对称双语言结构（`go/`、`python/`、`docs/`），清理早期根目录散件
- Go SDK 模块路径规范为 `github.com/dnsjia/sslmanage-sdk/go`
- 补齐 20 家 DNS 服务商常量与说明、证书导入/过滤、统一多云部署任务与重试、Agent 站点/IIS/K8s Secret 发现与 InCluster 清单接口
- 修复 Python SDK 失效旧路由并统一 `1.1.0` 版本号
- 新增 Go (`httptest`) 与 Python (`unittest`) 单元测试及 GitHub Actions CI
