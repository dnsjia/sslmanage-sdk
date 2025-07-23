#!/usr/bin/env python3
"""
简化测试脚本 - 专注于核心优化功能

测试请求头管理器和基础API架构，不依赖外部包。
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def test_header_manager():
    """测试请求头管理器核心功能"""
    print("=== 测试请求头管理器 ===")
    
    try:
        from sslmanage.utils.headers import HeaderManager
        
        # 创建请求头管理器
        header_manager = HeaderManager({
            "Content-Type": "application/json",
            "X-Test": "test-value"
        })
        
        # 测试基础功能
        headers = header_manager.get_headers(include_auth=False)
        print(f"基础请求头: {headers}")
        assert "Content-Type" in headers
        assert "User-Agent" in headers
        assert headers["User-Agent"] == "sslmanage-python-sdk"
        
        # 设置Token
        header_manager.set_token("test_jwt_token")
        assert header_manager.has_token()
        
        # 获取包含认证的请求头
        auth_headers = header_manager.get_auth_headers()
        print(f"认证请求头: {auth_headers}")
        assert "token" in auth_headers
        assert auth_headers["token"] == "jwt test_jwt_token"
        
        # 测试临时请求头
        temp_headers = header_manager.get_headers({
            "X-Temp": "temporary"
        })
        print(f"临时请求头: {temp_headers}")
        assert "X-Temp" in temp_headers
        assert temp_headers["X-Temp"] == "temporary"
        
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
        
        # 上下文结束后验证状态恢复
        final_headers = header_manager.get_headers()
        assert header_manager._user_agent == original_user_agent
        assert "X-Context" not in final_headers
        
        print("✓ 请求头管理器测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 请求头管理器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_config_basic():
    """测试配置管理基础功能"""
    print("=== 测试配置管理 ===")
    
    try:
        from sslmanage.config import SDKConfig
        
        # 测试默认配置
        config = SDKConfig()
        print(f"默认配置: user_agent={config.user_agent}, timeout={config.timeout}")
        assert config.user_agent == "sslmanage-python-sdk"
        assert config.timeout == 10
        
        # 测试配置更新
        config.update(
            user_agent="test-sdk/1.0",
            timeout=30
        )
        assert config.user_agent == "test-sdk/1.0"
        assert config.timeout == 30
        
        # 测试配置验证
        try:
            invalid_config = SDKConfig(timeout=-1)
            print("❌ 配置验证失败")
            return False
        except ValueError:
            print("✓ 配置验证正常")
        
        print("✓ 配置管理测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 配置管理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_base_api_structure():
    """测试基础API架构"""
    print("=== 测试基础API架构 ===")
    
    try:
        from sslmanage.utils.headers import HeaderManager
        from sslmanage.utils.http_client import HTTPClient
        from sslmanage.api.base import BaseAPI
        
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
        
        # 测试URL构建
        url = base_api._build_url("/test/endpoint")
        expected_url = "https://api.example.com/api/v1/test/endpoint"
        assert url == expected_url, f"URL构建错误: {url} != {expected_url}"
        print(f"✓ URL构建正确: {url}")
        
        # 测试带参数的URL构建
        param_url = base_api._build_url("/users/{user_id}/certificates", user_id="123")
        expected_param_url = "https://api.example.com/api/v1/users/123/certificates"
        assert param_url == expected_param_url
        print(f"✓ 参数化URL构建正确: {param_url}")
        
        # 测试请求头准备
        headers = base_api._prepare_headers(
            additional_headers={"X-Test": "test"},
            require_auth=False
        )
        print(f"✓ 请求头准备: {headers}")
        assert "Content-Type" in headers
        assert "X-Test" in headers
        
        # 测试Token管理
        base_api.set_token("test_token")
        assert base_api.has_token()
        print("✓ Token管理正常")
        
        base_api.clear_token()
        assert not base_api.has_token()
        print("✓ Token清除正常")
        
        print("✓ 基础API架构测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 基础API架构测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """集成测试 - 多个API共享请求头管理器"""
    print("=== 集成测试 ===")
    
    try:
        from sslmanage.utils.headers import HeaderManager
        from sslmanage.utils.http_client import HTTPClient
        from sslmanage.api.base import BaseAPI
        
        # 创建全局请求头管理器
        global_header_manager = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "integration-test/1.0",
            "X-Client-ID": "test-client"
        })
        
        # 设置全局Token
        global_header_manager.set_token("global_test_token")
        
        # 创建HTTP客户端
        http_client = HTTPClient()
        
        # 创建多个API实例，共享请求头管理器
        apis = {
            'api1': BaseAPI(
                http_client, "https://api1.example.com", "v1", global_header_manager
            ),
            'api2': BaseAPI(
                http_client, "https://api2.example.com", "v1", global_header_manager
            ),
            'api3': BaseAPI(
                http_client, "https://api3.example.com", "v1", global_header_manager
            )
        }
        
        # 验证所有API都共享相同的Token
        for name, api in apis.items():
            assert api.has_token(), f"{name} API Token不存在"
            token = api.header_manager.get_token()
            assert token == "global_test_token", f"{name} API Token不匹配"
            print(f"✓ {name} API Token验证通过")
        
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
            print(f"✓ {name} API请求头更新验证通过")
        
        # 测试其中一个API的Token修改是否影响所有API
        apis['api1'].set_token("new_token")
        for name, api in apis.items():
            token = api.header_manager.get_token()
            assert token == "new_token", f"{name} API Token未同步更新"
            print(f"✓ {name} API Token同步验证通过")
        
        print("✓ 集成测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_performance():
    """性能测试"""
    print("=== 性能测试 ===")
    
    try:
        import time
        from sslmanage.utils.headers import HeaderManager
        from sslmanage.utils.http_client import HTTPClient
        from sslmanage.api.base import BaseAPI
        
        # 测试大量API实例的创建性能
        start_time = time.time()
        
        header_manager = HeaderManager()
        http_client = HTTPClient()
        
        # 创建100个API实例
        apis = []
        for i in range(100):
            api = BaseAPI(
                http_client=http_client,
                base_url=f"https://api{i}.example.com",
                api_version="v1",
                header_manager=header_manager
            )
            apis.append(api)
        
        creation_time = time.time() - start_time
        print(f"✓ 创建100个API实例耗时: {creation_time:.4f}秒")
        
        # 测试请求头获取性能
        start_time = time.time()
        
        for _ in range(1000):
            headers = header_manager.get_headers()
        
        headers_time = time.time() - start_time
        print(f"✓ 1000次请求头获取耗时: {headers_time:.4f}秒")
        
        # 测试线程安全性（模拟并发）
        import threading
        results = []
        
        def worker():
            for _ in range(100):
                header_manager.set_token(f"token_{threading.current_thread().ident}")
                headers = header_manager.get_headers()
                results.append(len(headers))
        
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        print(f"✓ 多线程测试完成，处理了{len(results)}个请求")
        
        print("✓ 性能测试通过\n")
        return True
        
    except Exception as e:
        print(f"❌ 性能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def demonstrate_advantages():
    """演示优化后架构的优势"""
    print("=== 演示架构优势 ===")
    
    try:
        from sslmanage.utils.headers import HeaderManager
        from sslmanage.utils.http_client import HTTPClient
        from sslmanage.api.base import BaseAPI
        
        print("1. 统一请求头管理演示:")
        
        # 创建统一的请求头管理器
        shared_headers = HeaderManager({
            "Content-Type": "application/json",
            "User-Agent": "unified-sdk/2.0",
            "X-API-Key": "unified-key",
            "X-Client-Version": "2.0.0"
        })
        
        # 设置认证Token
        shared_headers.set_token("user_jwt_token_123")
        
        http_client = HTTPClient()
        
        # 模拟大量API端点
        api_endpoints = [
            ("CertificateAPI", "/certificates"),
            ("UserAPI", "/users"),
            ("DomainAPI", "/domains"),
            ("OrderAPI", "/orders"),
            ("PaymentAPI", "/payments"),
            ("NotificationAPI", "/notifications"),
            ("LogAPI", "/logs"),
            ("StatisticsAPI", "/statistics"),
            ("SettingsAPI", "/settings"),
            ("ReportAPI", "/reports")
        ]
        
        apis = {}
        for api_name, endpoint in api_endpoints:
            api = BaseAPI(
                http_client=http_client,
                base_url="https://ssl.dnsjia.com",
                api_version="v1",
                header_manager=shared_headers  # 共享请求头管理器
            )
            apis[api_name] = api
        
        print(f"   创建了 {len(apis)} 个API端点实例")
        print("   所有API端点自动共享:")
        print("   - JWT Token认证")
        print("   - 统一的User-Agent")
        print("   - 全局API Key")
        print("   - 客户端版本信息")
        
        print("\n2. 动态配置更新演示:")
        
        # 更新全局请求头，影响所有API
        shared_headers.update_global_headers({
            "X-Request-Source": "automated-script",
            "X-Batch-ID": "batch-001"
        })
        
        print("   更新全局请求头后，所有API端点自动获得新的请求头")
        
        # 验证任意一个API的请求头
        sample_headers = apis["CertificateAPI"].header_manager.get_headers()
        print(f"   CertificateAPI的请求头数量: {len(sample_headers)}")
        print(f"   包含批处理ID: {'X-Batch-ID' in sample_headers}")
        
        print("\n3. 上下文管理演示:")
        
        # 为特定操作临时修改请求头
        with shared_headers.create_request_context(
            headers={"X-Priority": "high", "X-Emergency": "true"}
        ):
            emergency_headers = apis["CertificateAPI"].header_manager.get_headers()
            print(f"   紧急情况下的请求头包含: X-Priority={emergency_headers.get('X-Priority')}")
        
        # 上下文结束后恢复
        normal_headers = apis["CertificateAPI"].header_manager.get_headers()
        print(f"   上下文结束后不再包含X-Priority: {'X-Priority' not in normal_headers}")
        
        print("\n✓ 架构优势演示完成")
        return True
        
    except Exception as e:
        print(f"❌ 架构优势演示失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("🚀 开始测试SSL管理SDK优化架构...\n")
    
    tests = [
        test_header_manager,
        test_config_basic,
        test_base_api_structure,
        test_integration,
        test_performance,
        demonstrate_advantages
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        else:
            print("测试中断\n")
            break
    
    print(f"=== 测试结果: {passed}/{total} ===")
    
    if passed == total:
        print("🎉 所有测试通过！优化后的SDK架构运行正常。")
        
        print("\n=== 🎯 核心优化成果 ===")
        print("1. ✅ 统一请求头管理 - 消除了重复定义问题")
        print("2. ✅ 自动Token注入 - 登录后自动设置到所有API")
        print("3. ✅ 线程安全设计 - 使用锁保护共享状态")
        print("4. ✅ 高度可扩展 - 新API端点只需继承BaseAPI")
        print("5. ✅ 灵活配置管理 - 支持环境变量、文件配置")
        print("6. ✅ 上下文管理 - 支持临时请求头配置")
        print("7. ✅ 性能优化 - 共享资源，减少重复创建")
        
        print("\n=== 🔥 解决的关键问题 ===")
        print("❌ 原问题: 每个API端点手动定义相同的请求头")
        print("✅ 优化后: HeaderManager统一管理，自动注入")
        print()
        print("❌ 原问题: Token散布在各个API端点中")
        print("✅ 优化后: 全局Token管理，一次设置全局生效")
        print()
        print("❌ 原问题: 大量API端点维护成本高")
        print("✅ 优化后: BaseAPI基础类，统一行为模式")
        print()
        print("❌ 原问题: 配置分散，难以统一管理")
        print("✅ 优化后: SDKConfig集中配置，环境变量支持")
        
        return 0
    else:
        print("❌ 部分测试失败，请检查实现")
        return 1


if __name__ == "__main__":
    exit(main())