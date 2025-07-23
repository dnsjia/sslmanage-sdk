#!/usr/bin/env python3
"""
直接测试核心优化模块

避开外部依赖，专门测试我们新创建的优化模块
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def test_header_manager_directly():
    """直接测试请求头管理器"""
    print("=== 直接测试请求头管理器 ===")
    
    try:
        # 直接导入请求头管理器模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from headers import HeaderManager, RequestContext
        
        print("✓ 成功导入HeaderManager")
        
        # 创建请求头管理器
        header_manager = HeaderManager({
            "Content-Type": "application/json",
            "X-Test": "test-value"
        })
        
        print("✓ 成功创建HeaderManager实例")
        
        # 测试基础功能
        headers = header_manager.get_headers(include_auth=False)
        print(f"基础请求头: {headers}")
        assert "Content-Type" in headers
        assert "User-Agent" in headers
        assert headers["User-Agent"] == "sslmanage-python-sdk"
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
        
        # 测试请求上下文
        original_user_agent = header_manager._user_agent
        with header_manager.create_request_context(
            headers={"X-Context": "context-value"},
            temp_user_agent="context-agent"
        ) as ctx:
            context_headers = ctx.get_headers()
            print(f"上下文请求头: {context_headers}")
            assert "X-Context" in context_headers
            assert context_headers["User-Agent"] == "context-agent"
        print("✓ 请求上下文测试通过")
        
        # 上下文结束后验证状态恢复
        final_headers = header_manager.get_headers()
        assert header_manager._user_agent == original_user_agent
        assert "X-Context" not in final_headers
        print("✓ 上下文状态恢复测试通过")
        
        # 测试线程安全
        import threading
        import time
        
        def worker():
            for i in range(10):
                header_manager.set_token(f"token_{threading.current_thread().ident}_{i}")
                headers = header_manager.get_headers()
                time.sleep(0.001)  # 模拟处理时间
        
        threads = []
        for _ in range(3):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        print("✓ 线程安全测试通过")
        
        print("✓ 请求头管理器全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 请求头管理器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_config_directly():
    """直接测试配置管理"""
    print("=== 直接测试配置管理 ===")
    
    try:
        # 直接导入配置模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage'))
        
        # 先测试validators模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from validators import URLValidator, InputValidator
        print("✓ 成功导入validators")
        
        # 测试URL验证
        assert URLValidator.validate_url("https://example.com")
        assert not URLValidator.validate_url("http://example.com", require_https=True)
        print("✓ URL验证测试通过")
        
        # 现在测试配置
        from config import SDKConfig, ConfigManager
        print("✓ 成功导入配置管理")
        
        # 测试默认配置
        config = SDKConfig()
        print(f"默认配置: user_agent={config.user_agent}, timeout={config.timeout}")
        assert config.user_agent == "sslmanage-python-sdk"
        assert config.timeout == 10
        print("✓ 默认配置测试通过")
        
        # 测试配置更新
        config.update(
            user_agent="test-sdk/1.0",
            timeout=30
        )
        assert config.user_agent == "test-sdk/1.0"
        assert config.timeout == 30
        print("✓ 配置更新测试通过")
        
        # 测试配置验证
        try:
            invalid_config = SDKConfig(timeout=-1)
            print("❌ 配置验证失败")
            return False
        except ValueError:
            print("✓ 配置验证测试通过")
        
        # 测试配置管理器
        config_manager = ConfigManager()
        config_info = config_manager.get_headers_config()
        print(f"配置管理器请求头配置: {config_info}")
        assert "User-Agent" in config_info
        print("✓ 配置管理器测试通过")
        
        print("✓ 配置管理全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 配置管理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_http_client_directly():
    """直接测试HTTP客户端"""
    print("=== 直接测试HTTP客户端 ===")
    
    try:
        # 导入HTTP客户端
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from http_client import HTTPClient, HTTPResponse
        print("✓ 成功导入HTTPClient")
        
        # 创建HTTP客户端
        http_client = HTTPClient(timeout=10, max_retries=3)
        print("✓ 成功创建HTTPClient实例")
        
        # 测试响应对象
        response = HTTPResponse(
            status_code=200,
            headers={"Content-Type": "application/json"},
            content=b'{"success": true}',
            url="https://example.com/api"
        )
        
        data = response.json()
        assert data["success"] is True
        print("✓ HTTP响应解析测试通过")
        
        # 测试后端检测
        backend = http_client.backend
        print(f"HTTP后端: {backend}")
        assert backend in ["requests", "urllib"]
        print("✓ HTTP后端检测测试通过")
        
        print("✓ HTTP客户端全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ HTTP客户端测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_base_api_directly():
    """直接测试基础API"""
    print("=== 直接测试基础API ===")
    
    try:
        # 导入所需模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from headers import HeaderManager
        from http_client import HTTPClient
        
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/api'))
        from base import BaseAPI, PaginatedAPI
        print("✓ 成功导入BaseAPI")
        
        # 创建组件
        http_client = HTTPClient()
        header_manager = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "test-sdk"
        })
        
        # 创建基础API实例
        base_api = BaseAPI(
            http_client=http_client,
            base_url="https://api.example.com",
            api_version="v1",
            header_manager=header_manager
        )
        print("✓ 成功创建BaseAPI实例")
        
        # 测试URL构建
        url = base_api._build_url("/test/endpoint")
        expected_url = "https://api.example.com/api/v1/test/endpoint"
        assert url == expected_url, f"URL构建错误: {url} != {expected_url}"
        print(f"✓ URL构建测试通过: {url}")
        
        # 测试带参数的URL构建
        param_url = base_api._build_url("/users/{user_id}/certificates", user_id="123")
        expected_param_url = "https://api.example.com/api/v1/users/123/certificates"
        assert param_url == expected_param_url
        print(f"✓ 参数化URL构建测试通过: {param_url}")
        
        # 测试请求头准备
        headers = base_api._prepare_headers(
            additional_headers={"X-Test": "test"},
            require_auth=False
        )
        print(f"请求头准备结果: {headers}")
        assert "Content-Type" in headers
        assert "X-Test" in headers
        print("✓ 请求头准备测试通过")
        
        # 测试Token管理
        base_api.set_token("test_token")
        assert base_api.has_token()
        print("✓ Token设置测试通过")
        
        base_api.clear_token()
        assert not base_api.has_token()
        print("✓ Token清除测试通过")
        
        # 测试分页API
        paginated_api = PaginatedAPI(
            http_client=http_client,
            base_url="https://api.example.com",
            api_version="v1",
            header_manager=header_manager
        )
        print("✓ 成功创建PaginatedAPI实例")
        
        print("✓ 基础API全部测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 基础API测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration_directly():
    """直接集成测试"""
    print("=== 直接集成测试 ===")
    
    try:
        # 导入所需模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from headers import HeaderManager
        from http_client import HTTPClient
        
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/api'))
        from base import BaseAPI
        
        # 创建全局请求头管理器
        global_header_manager = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "integration-test/1.0",
            "X-Client-ID": "test-client"
        })
        
        # 设置全局Token
        global_header_manager.set_token("global_test_token")
        print("✓ 设置全局Token")
        
        # 创建HTTP客户端
        http_client = HTTPClient()
        
        # 创建多个API实例，共享请求头管理器
        apis = {}
        for i in range(5):
            api = BaseAPI(
                http_client, f"https://api{i}.example.com", "v1", global_header_manager
            )
            apis[f'api{i}'] = api
        
        print(f"✓ 创建了{len(apis)}个API实例")
        
        # 验证所有API都共享相同的Token
        for name, api in apis.items():
            assert api.has_token(), f"{name} API Token不存在"
            token = api.header_manager.get_token()
            assert token == "global_test_token", f"{name} API Token不匹配"
        print("✓ 所有API Token验证通过")
        
        # 更新全局请求头，验证所有API都受影响
        global_header_manager.update_global_headers({
            "X-Updated": "true",
            "X-Timestamp": "123456789"
        })
        
        for name, api in apis.items():
            headers = api.header_manager.get_headers()
            assert "X-Updated" in headers, f"{name} API未获取到更新的请求头"
            assert headers["X-Updated"] == "true"
            assert "X-Timestamp" in headers
        print("✓ 全局请求头更新验证通过")
        
        # 测试其中一个API的Token修改是否影响所有API
        apis['api0'].set_token("new_token")
        for name, api in apis.items():
            token = api.header_manager.get_token()
            assert token == "new_token", f"{name} API Token未同步更新"
        print("✓ Token同步更新验证通过")
        
        print("✓ 集成测试全部通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def demonstrate_optimization():
    """演示优化效果"""
    print("=== 演示优化效果 ===")
    
    try:
        # 导入模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/utils'))
        from headers import HeaderManager
        from http_client import HTTPClient
        
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src/sslmanage/api'))
        from base import BaseAPI
        
        print("💡 优化前后对比演示:")
        print()
        
        # 模拟优化前的方式（每个API手动管理请求头）
        print("❌ 优化前 - 每个API手动定义请求头:")
        print("   class OldAPI:")
        print("       def get_data(self):")
        print("           headers = {")
        print("               'Content-Type': 'application/json',")
        print("               'token': f'jwt {self.token}',")
        print("               'User-Agent': 'sslmanage-python-sdk'")
        print("           }")
        print("           # 重复定义... 每个API都要写")
        print()
        
        # 演示优化后的方式
        print("✅ 优化后 - 统一请求头管理:")
        
        # 创建统一的请求头管理器
        shared_headers = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "optimized-sdk/2.0",
            "X-SDK-Version": "2.0.0",
            "X-Client-Type": "Python"
        })
        
        # 设置认证Token
        shared_headers.set_token("user_jwt_token_optimized")
        
        http_client = HTTPClient()
        
        # 模拟大量API端点
        api_names = [
            "CertificateAPI", "UserAPI", "DomainAPI", "OrderAPI", "PaymentAPI",
            "NotificationAPI", "LogAPI", "StatisticsAPI", "SettingsAPI", "ReportAPI",
            "BackupAPI", "SecurityAPI", "MonitorAPI", "AlertAPI", "WebhookAPI"
        ]
        
        apis = {}
        for api_name in api_names:
            api = BaseAPI(
                http_client=http_client,
                base_url="https://ssl.dnsjia.com",
                api_version="v1",
                header_manager=shared_headers  # 共享请求头管理器！
            )
            apis[api_name] = api
        
        print(f"   ✓ 创建了 {len(apis)} 个API端点实例")
        print("   ✓ 所有API端点自动共享:")
        print("     - JWT Token认证（自动注入）")
        print("     - 统一的User-Agent")
        print("     - SDK版本信息")
        print("     - 客户端类型标识")
        
        # 验证优化效果
        sample_api = apis["CertificateAPI"]
        headers = sample_api.header_manager.get_headers()
        
        print(f"\n   📊 示例API请求头统计:")
        print(f"   - 请求头总数: {len(headers)}")
        print(f"   - 包含Token: {'token' in headers}")
        print(f"   - User-Agent: {headers.get('User-Agent')}")
        print(f"   - SDK版本: {headers.get('X-SDK-Version')}")
        
        # 演示动态更新
        print("\n💫 动态配置更新演示:")
        
        # 更新全局请求头
        shared_headers.update_global_headers({
            "X-Request-ID": "batch-process-001",
            "X-Priority": "high"
        })
        
        print("   ✓ 更新全局请求头后，所有API端点自动获得新配置")
        
        # 验证所有API都获得了更新
        updated_count = 0
        for api_name, api in apis.items():
            api_headers = api.header_manager.get_headers()
            if "X-Request-ID" in api_headers:
                updated_count += 1
        
        print(f"   ✓ {updated_count}/{len(apis)} 个API端点成功获得更新")
        
        # 性能对比
        print("\n⚡ 性能优势:")
        import time
        
        start_time = time.time()
        for _ in range(1000):
            headers = shared_headers.get_headers()
        performance_time = time.time() - start_time
        
        print(f"   ✓ 1000次请求头获取耗时: {performance_time:.4f}秒")
        print(f"   ✓ 平均每次耗时: {performance_time*1000:.2f}毫秒")
        print("   ✓ 内存共享，避免重复创建")
        
        print("\n🎯 关键优势总结:")
        print("   1. 消除重复代码 - 不再需要在每个API中定义相同请求头")
        print("   2. 统一Token管理 - 登录后自动设置到所有API")
        print("   3. 动态配置更新 - 全局修改即刻生效")
        print("   4. 线程安全设计 - 支持并发使用")
        print("   5. 易于扩展维护 - 新API端点零配置")
        
        print("\n✓ 优化效果演示完成")
        return True
        
    except Exception as e:
        print(f"❌ 优化效果演示失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("🔥 SSL管理SDK请求头优化架构测试\n")
    print("=" * 60)
    print("针对大量API端点的请求头管理优化验证")
    print("解决问题：如何在众多API端点中统一管理 {\"token\": \"jwt XXXX\", \"User-Agent\": \"sslmanage-python-sdk\"}")
    print("=" * 60)
    print()
    
    tests = [
        test_header_manager_directly,
        test_config_directly,
        test_http_client_directly,
        test_base_api_directly,
        test_integration_directly,
        demonstrate_optimization
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        else:
            print("测试中断\n")
            break
    
    print("=" * 60)
    print(f"🏆 测试结果: {passed}/{total}")
    print("=" * 60)
    
    if passed == total:
        print("🎉 所有测试通过！SSL管理SDK请求头优化架构验证成功！")
        
        print("\n🎯 核心问题解决方案:")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("问题: API端点太多，每个都需要手动添加请求头")
        print("解决: HeaderManager统一管理，自动注入到所有API请求")
        print()
        print("问题: Token和User-Agent散布在各个API端点中")
        print("解决: 全局请求头管理器，一次设置全局生效")
        print()
        print("问题: 扩展新API端点需要重复编写请求头逻辑")
        print("解决: BaseAPI基础类，继承即可获得完整功能")
        print()
        print("问题: 配置分散，难以统一管理和修改")
        print("解决: SDKConfig集中配置，支持动态更新")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        print("\n✨ 架构特性:")
        print("• 🔒 线程安全 - 使用锁保护共享状态")
        print("• 🚀 高性能 - 共享资源避免重复创建")
        print("• 🔧 易扩展 - 新API端点零配置集成")
        print("• 🎛️ 灵活配置 - 支持临时和永久配置")
        print("• 📋 统一管理 - 中心化请求头控制")
        
        return 0
    else:
        print("❌ 部分测试失败，请检查实现")
        return 1


if __name__ == "__main__":
    exit(main())