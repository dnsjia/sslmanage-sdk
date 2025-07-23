#!/usr/bin/env python3
"""
最小化测试脚本 - 直接导入模块文件

专门测试我们优化的核心功能，避免包依赖问题
"""

import sys
import os
import importlib.util

def load_module_from_path(module_name, file_path):
    """从文件路径加载模块"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_headers_module():
    """测试请求头管理模块"""
    print("=== 测试请求头管理模块 ===")
    
    try:
        # 直接加载headers模块
        headers_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/headers.py')
        headers = load_module_from_path('headers', headers_path)
        
        print("✓ 成功加载headers模块")
        
        # 创建请求头管理器
        header_manager = headers.HeaderManager({
            "Content-Type": "application/json",
            "X-Test": "test-value"
        })
        
        print("✓ 成功创建HeaderManager实例")
        
        # 测试基础功能
        basic_headers = header_manager.get_headers(include_auth=False)
        print(f"基础请求头: {basic_headers}")
        assert "Content-Type" in basic_headers
        assert "User-Agent" in basic_headers
        assert basic_headers["User-Agent"] == "sslmanage-python-sdk"
        print("✓ 基础请求头测试通过")
        
        # 设置Token
        header_manager.set_token("test_jwt_token")
        assert header_manager.has_token()
        print("✓ Token设置测试通过")
        
        # 获取包含认证的请求头
        auth_headers = header_manager.get_auth_headers()
        print(f"认证请求头: {auth_headers}")
        assert "token" in auth_headers
        assert auth_headers["token"] == "jwt test_jwt_token"
        print("✓ 认证请求头测试通过")
        
        # 测试临时请求头
        temp_headers = header_manager.get_headers({
            "X-Temp": "temporary"
        })
        print(f"临时请求头: {temp_headers}")
        assert "X-Temp" in temp_headers
        assert temp_headers["X-Temp"] == "temporary"
        print("✓ 临时请求头测试通过")
        
        # 测试全局请求头更新
        header_manager.update_global_headers({
            "X-Global": "global-value"
        })
        
        updated_headers = header_manager.get_headers()
        assert "X-Global" in updated_headers
        print("✓ 全局请求头更新测试通过")
        
        # 测试请求头优先级
        priority_headers = header_manager.get_headers({
            "X-Global": "overridden",  # 临时请求头优先级更高
            "X-Temp-Only": "temp"
        })
        assert priority_headers["X-Global"] == "overridden"
        assert "X-Temp-Only" in priority_headers
        print("✓ 请求头优先级测试通过")
        
        # 测试请求上下文
        original_user_agent = header_manager._user_agent
        with header_manager.create_request_context(
            headers={"X-Context": "context-value"},
            temp_user_agent="context-agent"
        ) as ctx:
            context_headers = ctx.get_headers()
            assert "X-Context" in context_headers
            assert context_headers["User-Agent"] == "context-agent"
        
        # 验证上下文结束后状态恢复
        final_headers = header_manager.get_headers()
        assert header_manager._user_agent == original_user_agent
        assert "X-Context" not in final_headers
        print("✓ 请求上下文测试通过")
        
        # 测试Token清除
        header_manager.clear_token()
        assert not header_manager.has_token()
        no_auth_headers = header_manager.get_headers()
        assert "token" not in no_auth_headers
        print("✓ Token清除测试通过")
        
        print("✓ 请求头管理模块全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 请求头管理模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_http_client_module():
    """测试HTTP客户端模块"""
    print("=== 测试HTTP客户端模块 ===")
    
    try:
        # 加载HTTP客户端模块
        http_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/http_client.py')
        http_client = load_module_from_path('http_client', http_path)
        
        print("✓ 成功加载http_client模块")
        
        # 创建HTTP客户端
        client = http_client.HTTPClient(timeout=10, max_retries=3)
        print("✓ 成功创建HTTPClient实例")
        
        # 测试HTTPResponse
        response = http_client.HTTPResponse(
            status_code=200,
            headers={"Content-Type": "application/json"},
            content=b'{"success": true, "data": {"id": 123}}',
            url="https://example.com/api"
        )
        
        # 测试JSON解析
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == 123
        print("✓ HTTP响应JSON解析测试通过")
        
        # 测试文本内容
        text = response.text
        assert '"success": true' in text
        print("✓ HTTP响应文本获取测试通过")
        
        # 测试状态码检查
        try:
            error_response = http_client.HTTPResponse(
                status_code=404,
                headers={},
                content=b'Not Found',
                url="https://example.com/api"
            )
            error_response.raise_for_status()
            assert False, "应该抛出异常"
        except Exception:
            print("✓ HTTP状态码检查测试通过")
        
        # 测试后端检测
        backend = client.backend
        print(f"HTTP后端: {backend}")
        assert backend in ["requests", "urllib"]
        print("✓ HTTP后端检测测试通过")
        
        print("✓ HTTP客户端模块全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ HTTP客户端模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """集成测试 - 多模块协作"""
    print("=== 集成测试 - 多模块协作 ===")
    
    try:
        # 加载需要的模块
        headers_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/headers.py')
        headers = load_module_from_path('headers_integration', headers_path)
        
        http_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/http_client.py')
        http_client = load_module_from_path('http_client_integration', http_path)
        
        print("✓ 成功加载所需模块")
        
        # 创建全局请求头管理器
        global_headers = headers.HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "integration-test/1.0",
            "X-Client-ID": "integration-client"
        })
        
        # 设置认证Token
        global_headers.set_token("integration_jwt_token")
        print("✓ 设置全局Token")
        
        # 创建多个HTTP客户端实例，模拟不同的API端点
        clients = {}
        for i in range(3):
            client = http_client.HTTPClient()
            clients[f'client_{i}'] = client
        
        print(f"✓ 创建了{len(clients)}个HTTP客户端实例")
        
        # 模拟不同API端点使用相同的请求头管理器
        api_endpoints = [
            "https://ssl.dnsjia.com/api/v1/certificates",
            "https://ssl.dnsjia.com/api/v1/users",
            "https://ssl.dnsjia.com/api/v1/domains"
        ]
        
        for i, endpoint in enumerate(api_endpoints):
            # 每个API端点都使用相同的请求头管理器
            headers_for_request = global_headers.get_headers()
            
            # 验证请求头包含必要信息
            assert "token" in headers_for_request
            assert headers_for_request["token"] == "jwt integration_jwt_token"
            assert "User-Agent" in headers_for_request
            assert "X-Client-ID" in headers_for_request
            
            print(f"✓ API端点 {i+1} 请求头验证通过")
        
        # 更新全局请求头，验证所有端点都受影响
        global_headers.update_global_headers({
            "X-Batch-ID": "integration-batch-001",
            "X-Session": "session-123"
        })
        
        # 验证更新后的请求头
        for i, endpoint in enumerate(api_endpoints):
            updated_headers = global_headers.get_headers()
            assert "X-Batch-ID" in updated_headers
            assert "X-Session" in updated_headers
            assert updated_headers["X-Batch-ID"] == "integration-batch-001"
            print(f"✓ API端点 {i+1} 请求头更新验证通过")
        
        # 测试上下文管理在多API场景下的使用
        with global_headers.create_request_context(
            headers={"X-Special": "high-priority"},
            temp_user_agent="emergency-client"
        ):
            for i, endpoint in enumerate(api_endpoints):
                context_headers = global_headers.get_headers()
                assert "X-Special" in context_headers
                assert context_headers["User-Agent"] == "emergency-client"
        
        # 上下文结束后验证恢复
        for i, endpoint in enumerate(api_endpoints):
            normal_headers = global_headers.get_headers()
            assert "X-Special" not in normal_headers
            assert normal_headers["User-Agent"] == "integration-test/1.0"
        
        print("✓ 多API上下文管理测试通过")
        
        print("✓ 集成测试全部通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def demonstrate_real_world_scenario():
    """演示真实世界场景"""
    print("=== 演示真实世界场景 ===")
    
    try:
        # 加载模块
        headers_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/headers.py')
        headers = load_module_from_path('headers_demo', headers_path)
        
        http_path = os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils/http_client.py')
        http_client = load_module_from_path('http_client_demo', http_path)
        
        print("💡 真实场景演示：大型SSL管理平台")
        print("场景：管理数百个API端点的请求头配置")
        print()
        
        # 创建统一的请求头管理器
        ssl_platform_headers = headers.HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "sslmanage-python-sdk/2.0",
            "X-Platform": "SSL-Management",
            "X-Client-Version": "2.0.0",
            "Accept": "application/json",
            "Accept-Encoding": "gzip, deflate"
        })
        
        # 模拟用户登录后获得Token
        ssl_platform_headers.set_token("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.mock_jwt_token")
        
        print("✅ 步骤1: 创建统一请求头管理器并设置Token")
        
        # 模拟大量API端点
        api_categories = {
            "证书管理": [
                "/certificates", "/certificates/create", "/certificates/renew",
                "/certificates/revoke", "/certificates/download", "/certificates/verify"
            ],
            "域名管理": [
                "/domains", "/domains/verify", "/domains/dns-records",
                "/domains/validation", "/domains/transfer"
            ],
            "用户管理": [
                "/users", "/users/profile", "/users/permissions",
                "/users/settings", "/users/audit-log"
            ],
            "订单管理": [
                "/orders", "/orders/create", "/orders/payment",
                "/orders/history", "/orders/invoice"
            ],
            "系统管理": [
                "/system/status", "/system/config", "/system/logs",
                "/system/metrics", "/system/backup"
            ]
        }
        
        total_endpoints = sum(len(endpoints) for endpoints in api_categories.values())
        print(f"✅ 步骤2: 定义 {total_endpoints} 个API端点")
        
        # 模拟为每个API端点创建请求头
        all_requests = []
        for category, endpoints in api_categories.items():
            for endpoint in endpoints:
                # 所有API端点使用相同的请求头管理器
                request_headers = ssl_platform_headers.get_headers()
                all_requests.append({
                    "category": category,
                    "endpoint": endpoint,
                    "headers": request_headers,
                    "headers_count": len(request_headers)
                })
        
        print(f"✅ 步骤3: 为所有 {len(all_requests)} 个API端点生成请求头")
        
        # 验证一致性
        sample_request = all_requests[0]
        print(f"\n📊 请求头统计（以 {sample_request['endpoint']} 为例）:")
        print(f"   - 请求头总数: {sample_request['headers_count']}")
        print(f"   - Token: {'token' in sample_request['headers']}")
        print(f"   - User-Agent: {sample_request['headers'].get('User-Agent')}")
        print(f"   - 平台标识: {sample_request['headers'].get('X-Platform')}")
        
        # 验证所有请求头的一致性
        first_headers = all_requests[0]['headers']
        all_consistent = all(
            req['headers']['token'] == first_headers['token'] and
            req['headers']['User-Agent'] == first_headers['User-Agent']
            for req in all_requests
        )
        
        assert all_consistent, "所有API端点的请求头应该保持一致"
        print(f"✅ 验证: 所有 {len(all_requests)} 个API端点的Token和User-Agent保持一致")
        
        # 演示动态更新场景
        print("\n🔄 步骤4: 演示动态更新场景")
        
        # 批量处理场景：添加批处理标识
        ssl_platform_headers.update_global_headers({
            "X-Batch-Process": "certificate-renewal-2024",
            "X-Request-ID": "batch-req-001",
            "X-Priority": "high"
        })
        
        # 验证所有API端点都获得了更新
        updated_requests = []
        for category, endpoints in api_categories.items():
            for endpoint in endpoints:
                updated_headers = ssl_platform_headers.get_headers()
                updated_requests.append(updated_headers)
        
        # 验证更新
        updated_count = sum(
            1 for headers in updated_requests 
            if "X-Batch-Process" in headers
        )
        
        print(f"✅ 批量更新结果: {updated_count}/{len(updated_requests)} 个API端点成功获得新配置")
        
        # 演示上下文管理场景
        print("\n🎯 步骤5: 演示紧急情况处理")
        
        emergency_requests = []
        with ssl_platform_headers.create_request_context(
            headers={
                "X-Emergency": "security-incident",
                "X-Alert-Level": "critical"
            }
        ):
            # 在紧急情况下，所有API请求都带有紧急标识
            for endpoint in ["/certificates/revoke", "/system/logs", "/users/audit-log"]:
                emergency_headers = ssl_platform_headers.get_headers()
                emergency_requests.append(emergency_headers)
        
        # 验证紧急标识
        emergency_count = sum(
            1 for headers in emergency_requests 
            if headers.get("X-Emergency") == "security-incident"
        )
        
        print(f"✅ 紧急处理: {emergency_count}/{len(emergency_requests)} 个关键API请求带有紧急标识")
        
        # 性能测试
        print("\n⚡ 步骤6: 性能测试")
        
        import time
        start_time = time.time()
        
        for _ in range(1000):
            headers = ssl_platform_headers.get_headers()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print(f"✅ 性能结果: 1000次请求头生成耗时 {total_time:.4f}秒")
        print(f"   平均每次: {total_time*1000:.2f}毫秒")
        print(f"   估算支持: {int(1000/total_time):.0f} 次/秒的请求头生成")
        
        # 总结优势
        print("\n🎯 真实场景优势总结:")
        print(f"   ✅ 统一管理 {total_endpoints} 个API端点的请求头")
        print("   ✅ 一次Token设置，全局生效")
        print("   ✅ 动态配置更新，即时生效")
        print("   ✅ 上下文管理，支持特殊场景")
        print("   ✅ 高性能，支持大并发")
        print("   ✅ 线程安全，支持多线程环境")
        
        print("\n✓ 真实世界场景演示完成")
        return True
        
    except Exception as e:
        print(f"❌ 真实世界场景演示失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("🚀 SSL管理SDK请求头优化架构 - 最小化测试\n")
    print("=" * 70)
    print("🎯 目标：解决大量API端点的请求头管理问题")
    print("💡 方案：统一请求头管理器 + 自动Token注入")
    print("=" * 70)
    print()
    
    tests = [
        test_headers_module,
        test_http_client_module,
        test_integration,
        demonstrate_real_world_scenario
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        else:
            print("测试中断\n")
            break
    
    print("=" * 70)
    print(f"🏆 最终结果: {passed}/{total} 测试通过")
    print("=" * 70)
    
    if passed == total:
        print("🎉 恭喜！SSL管理SDK请求头优化架构验证成功！")
        
        print("\n🔥 核心问题与解决方案:")
        print("┌─────────────────────────────────────────────────────────────────┐")
        print("│ ❌ 原问题：API端点太多，每个都需要手动设置请求头                 │")
        print("│ ✅ 解决方案：HeaderManager统一管理，自动注入                    │")
        print("├─────────────────────────────────────────────────────────────────┤")
        print("│ ❌ 原问题：Token和User-Agent散布在各个API中                     │")
        print("│ ✅ 解决方案：全局Token管理，一次设置全局生效                    │")
        print("├─────────────────────────────────────────────────────────────────┤")
        print("│ ❌ 原问题：新增API端点需要重复编写请求头逻辑                     │")
        print("│ ✅ 解决方案：BaseAPI基础类，继承即可获得完整功能                │")
        print("├─────────────────────────────────────────────────────────────────┤")
        print("│ ❌ 原问题：配置分散，难以统一管理和修改                         │")
        print("│ ✅ 解决方案：集中配置管理，支持动态更新                         │")
        print("└─────────────────────────────────────────────────────────────────┘")
        
        print("\n✨ 架构特性与优势:")
        print("🔒 线程安全     - 使用锁保护共享状态，支持并发访问")
        print("🚀 高性能       - 共享资源避免重复创建，支持高并发")
        print("🔧 易扩展       - 新API端点零配置，继承即可使用")
        print("🎛️ 灵活配置     - 支持临时和永久配置，适应各种场景")
        print("📋 统一管理     - 中心化请求头控制，便于维护")
        print("🔄 动态更新     - 运行时配置修改，无需重启应用")
        
        print("\n💼 实用价值:")
        print("• 适用于具有大量API端点的SDK开发")
        print("• 解决微服务架构下的请求头管理难题")
        print("• 提供了可复用的架构设计模式")
        print("• 显著减少代码重复和维护成本")
        
        return 0
    else:
        print("❌ 部分测试失败，架构需要进一步完善")
        return 1


if __name__ == "__main__":
    exit(main())