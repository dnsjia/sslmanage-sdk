#!/usr/bin/env python3
"""
SSL管理系统 Python SDK 基础使用示例
"""

import os
import sys

# 添加SDK路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sslmanage_sdk import Client, SSLManageException

def main():
    # 从环境变量获取配置
    base_url = os.getenv("SSLMANAGE_BASE_URL", "http://localhost:38383")
    access_key_id = os.getenv("SSLMANAGE_ACCESS_KEY_ID", "")
    secret_key = os.getenv("SSLMANAGE_SECRET_KEY", "")

    if not access_key_id or not secret_key:
        print("请设置环境变量 SSLMANAGE_ACCESS_KEY_ID 和 SSLMANAGE_SECRET_KEY")
        return

    print("=== SSL管理系统 Python SDK 基础示例 ===")
    print(f"Base URL: {base_url}")
    print()

    # 创建客户端
    client = Client(
        base_url=base_url,
        access_key_id=access_key_id,
        secret_key=secret_key
    )

    try:
        # 测试连接
        print("🔗 测试连接...")
        if client.test_connection():
            print("✓ 连接成功")
        else:
            print("✗ 连接失败")
            return

        # 演示SSL证书管理
        print("\n🔐 SSL证书管理示例...")
        demo_ssl_management(client)

        # 演示Agent管理  
        print("\n🤖 Agent管理示例...")
        demo_agent_management(client)

        # 演示联系人管理
        print("\n👥 联系人管理示例...")
        demo_contact_management(client)

        # 演示监控管理
        print("\n📊 监控管理示例...")
        demo_monitor_management(client)

        # 演示AccessKey管理
        print("\n🔑 AccessKey管理示例...")
        demo_access_key_management(client)

        print("\n🎉 所有示例执行完成！")

    except SSLManageException as e:
        print(f"❌ SDK错误: {e}")
    except Exception as e:
        print(f"❌ 未知错误: {e}")

def demo_ssl_management(client):
    """演示SSL证书管理"""
    try:
        # 获取SSL证书列表
        print("获取SSL证书列表...")
        cert_result = client.domain.list_ssl_certificates(page=1, page_size=10, keyword="")
        
        print(f"✓ 证书总数: {cert_result['total']}")
        print(f"当前页: {cert_result['page']}/{cert_result.get('pageSize', 10)}")

        certificates = cert_result.get('certificates', [])
        if certificates:
            print("前几个证书:")
            for i, cert in enumerate(certificates[:3]):
                domain_str = ', '.join(cert.domain) if isinstance(cert.domain, list) else cert.domain
                print(f"  {i+1}. {domain_str} (ID: {cert.id}, 状态: {cert.status})")
            
            # 演示证书下载
            first_cert = certificates[0]
            print(f"\n下载证书 {first_cert.id}...")
            try:
                cert_data = client.domain.download_ssl_certificate(
                    certificate_id=first_cert.id, 
                    web_server="nginx"
                )
                print(f"✓ 证书下载成功，大小: {len(cert_data)} 字节")
                
                # 保存到文件
                filename = f"certificate_{first_cert.id}.zip"
                client.domain.save_ssl_certificate(
                    filename=filename,
                    certificate_id=first_cert.id, 
                    web_server="nginx"
                )
                print(f"✓ 证书已保存到: {filename}")
                
            except Exception as e:
                print(f"✗ 证书下载失败: {e}")
        
        # 获取活跃证书
        print("\n获取活跃证书...")
        active_certs = client.domain.list_active_ssl_certificates()
        print(f"✓ 活跃证书数量: {len(active_certs)}")
        
    except Exception as e:
        print(f"✗ SSL证书管理失败: {e}")

def demo_agent_management(client):
    """演示Agent管理"""
    try:
        # 获取Agent列表
        agents = client.agent.list_agents(page=1, page_size=10)
        print(f"✓ Agent总数: {agents['total']}")
        
        # 展示前几个Agent
        agent_list = agents.get('agents', [])
        for i, agent in enumerate(agent_list[:3]):
            print(f"  {i+1}. {agent.name} (ID: {agent.id}, 状态: {agent.status})")
            
    except Exception as e:
        print(f"✗ Agent管理失败: {e}")

def demo_contact_management(client):
    """演示联系人管理"""
    try:
        # 获取联系人列表
        contacts = client.contact.list_contacts(page=1, page_size=10)
        print(f"✓ 联系人总数: {contacts['total']}")
        
        # 获取联系人组
        groups = client.contact.list_contact_groups()
        print(f"✓ 联系人组数量: {len(groups)}")
        
    except Exception as e:
        print(f"✗ 联系人管理失败: {e}")

def demo_monitor_management(client):
    """演示监控管理"""
    try:
        # 获取监控列表
        monitors = client.monitor.list_domain_monitors(page=1, page_size=10)
        print(f"✓ 监控规则总数: {monitors['total']}")
        
        # 获取告警列表
        alerts = client.monitor.list_alerts(page=1, page_size=10)
        print(f"✓ 告警总数: {alerts['total']}")
        
    except Exception as e:
        print(f"✗ 监控管理失败: {e}")

def demo_access_key_management(client):
    """演示 AccessKey 管理"""
    try:
        result = client.access_key.list_access_keys(page=1, page_size=10)
        print(f"✓ AccessKey 总数: {result.get('total', 0)}")

        for key in result.get('access_keys', [])[:3]:
            print(f"  - {key.name} ({key.access_key_id}) 启用: {key.is_active()}")

        first = (result.get('access_keys') or [None])[0]
        if first:
            logs = client.access_key.list_usage_logs(first.access_key_id, page=1, page_size=5)
            print(f"✓ 最近使用日志: {len(logs.get('logs', []))} 条")
    except SSLManageException as e:
        print(f"✗ AccessKey 管理失败: {e}")

if __name__ == "__main__":
    main()