package main

import (
	"fmt"
	"log"
	"os"

	sslmanage "github.com/dnsjia/sslmanage-sdk/go"
)

func main() {
	// 从环境变量获取配置
	baseURL := getEnv("SSLMANAGE_BASE_URL", "http://localhost:38383")
	accessKeyID := getEnv("SSLMANAGE_ACCESS_KEY_ID", "")
	secretKey := getEnv("SSLMANAGE_SECRET_KEY", "")

	if accessKeyID == "" || secretKey == "" {
		log.Fatal("请设置环境变量 SSLMANAGE_ACCESS_KEY_ID 和 SSLMANAGE_SECRET_KEY")
	}

	// 创建客户端
	client := sslmanage.NewClient(baseURL, accessKeyID, secretKey)

	fmt.Println("=== SSL管理系统 Go SDK 示例 ===")
	fmt.Printf("Base URL: %s\n", baseURL)
	fmt.Println()

	// 测试连接
	fmt.Println("🔗 测试连接...")
	if err := client.TestConnection(); err != nil {
		log.Fatalf("连接测试失败: %v", err)
	}
	fmt.Println("✓ 连接成功")

	// 演示 AccessKey 管理
	fmt.Println("\n🔑 AccessKey 管理示例...")
	demoAccessKeyManagement(client)

	// 演示Agent管理
	fmt.Println("\n📋 Agent管理示例...")
	demoAgentManagement(client)

	// 演示联系人管理
	fmt.Println("\n👥 联系人管理示例...")
	demoContactManagement(client)

	// 演示域名和SSL证书管理
	fmt.Println("\n🔐 域名和SSL证书管理示例...")
	domainSSLManagement(client)

	// 演示部署管理
	fmt.Println("\n🚀 部署管理示例...")
	demoDeployManagement(client)

	// 演示监控管理
	fmt.Println("\n📊 监控管理示例...")
	demoMonitorManagement(client)

	fmt.Println("\n🎉 所有示例执行完成！")
}

func demoAgentManagement(client *sslmanage.Client) {
	// 获取Agent列表
	agents, err := client.ListAgents(1, 10, "")
	if err != nil {
		fmt.Printf("✗ 获取Agent列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取Agent列表成功，总数: %d\n", agents.Total)

	// 展示前几个Agent
	for i, agent := range agents.Items {
		if i >= 3 {
			break
		}
		fmt.Printf("  - Agent: %s (ID: %d, 状态: %s)\n", agent.Name, agent.ID, agent.Status)
	}
}

func demoContactManagement(client *sslmanage.Client) {
	// 获取联系人列表
	contacts, err := client.ListContacts(1, 10)
	if err != nil {
		fmt.Printf("✗ 获取联系人列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取联系人列表成功，总数: %d\n", contacts.Total)

	// 获取联系人组列表
	groups, err := client.ListContactGroups()
	if err != nil {
		fmt.Printf("✗ 获取联系人组列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取联系人组列表成功，数量: %d\n", len(groups))
}

func domainSSLManagement(client *sslmanage.Client) {
	// 获取域名提供商列表
	providers, err := client.ListDomainProviders(1, 10, "")
	if err != nil {
		fmt.Printf("✗ 获取域名提供商列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取域名提供商列表成功，总数: %d\n", providers.Total)

	// 获取SSL证书列表
	certificates, err := client.ListSSLCertificates(1, 10, "")
	if err != nil {
		fmt.Printf("✗ 获取SSL证书列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取SSL证书列表成功，总数: %d\n", certificates.Total)

	// 展示前几个证书
	for i, cert := range certificates.Items {
		if i >= 3 {
			break
		}
		fmt.Printf("  - 证书: %v (ID: %d, 状态: %s)\n", cert.Domain, cert.ID, cert.Status)
	}

	// 获取活跃证书
	activeCerts, err := client.ListActiveSSLCertificates()
	if err != nil {
		fmt.Printf("✗ 获取活跃证书失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取活跃证书成功，数量: %d\n", len(activeCerts))
}

func demoDeployManagement(client *sslmanage.Client) {
	// 获取虚拟机部署任务列表
	vmTasks, err := client.ListVMDeployTasks(1, 10)
	if err != nil {
		fmt.Printf("✗ 获取VM部署任务失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取VM部署任务成功，总数: %d\n", vmTasks.Total)
}

func demoMonitorManagement(client *sslmanage.Client) {
	// 获取域名监控列表
	monitors, err := client.ListDomainMonitors(1, 10)
	if err != nil {
		fmt.Printf("✗ 获取域名监控列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取域名监控列表成功，总数: %d\n", monitors.Total)

	// 获取告警列表
	alerts, err := client.ListAlerts(1, 10)
	if err != nil {
		fmt.Printf("✗ 获取告警列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取告警列表成功，总数: %d\n", alerts.Total)
}

func demoAccessKeyManagement(client *sslmanage.Client) {
	keys, err := client.ListAccessKeys(1, 10, "")
	if err != nil {
		fmt.Printf("✗ 获取AccessKey列表失败: %v\n", err)
		return
	}
	fmt.Printf("✓ 获取AccessKey列表成功，总数: %d\n", keys.Total)

	for i, key := range keys.Items {
		if i >= 3 {
			break
		}
		fmt.Printf("  - %s (%s)\n", key.Name, key.AccessKeyID)
	}
}

func getEnv(key, defaultValue string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return defaultValue
}
