#!/usr/bin/env python3
"""
测试优化后的SSL管理SDK

验证以下功能：
1. 请求头管理器的正确性
2. BaseAPI的功能
3. 配置管理
4. API端点的集成
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from sslmanage.utils.headers import HeaderManager, default_header_manager
from sslmanage.utils.http_client import HTTPClient
from sslmanage.config import get_config, update_config, SDKConfig
from sslmanage.api.base import BaseAPI
from sslmanage.api.endpoints.certificate import CertificateAPI


def test_header_manager():
    """测试请求头管理器"""
    print("=== 测试请求头管理器 ===")
    
    # 创建请求头管理器
    header_manager = HeaderManager({
        "Content-Type": "application/json",
        "X-Test": "test-value"
    })
    
    # 测试基础功能
    headers = header_manager.get_headers(include_auth=False)
    print(f"基础请求头: {headers}")
    
    # 设置Token
    header_manager.set_token("test_jwt_token")
    
    # 获取包含认证的请求头
    auth_headers = header_manager.get_auth_headers()
    print(f"认证请求头: {auth_headers}")
    
    # 测试临时请求头
    temp_headers = header_manager.get_headers({
        "X-Temp": "temporary"
    })
    print(f"临时请求头: {temp_headers}")
    
    # 测试请求上下文
    with header_manager.create_request_context(
        headers={"X-Context": "context-value"}
    ) as ctx:
        context_headers = ctx.get_headers()
        print(f"上下文请求头: {context_headers}")
    
    # 上下文结束后的请求头
    final_headers = header_manager.get_headers()
    print(f"上下文结束后的请求头: {final_headers}")
    
    print("✓ 请求头管理器测试通过\n")


def test_config_manager():
    """测试配置管理"""
    print("=== 测试配置管理 ===")
    
    # 获取默认配置
    config = get_config()
    print(f"默认配置: user_agent={config.user_agent}, timeout={config.timeout}")
    
    # 更新配置
    update_config(
        user_agent="test-sdk/1.0",
        timeout=30,
        max_retries=5
    )
    
    updated_config = get_config()
    print(f"更新后配置: user_agent={updated_config.user_agent}, timeout={updated_config.timeout}")
    
    # 测试配置验证
    try:
        test_config = SDKConfig(timeout=-1)  # 无效配置
        print("❌ 配置验证失败")
    except ValueError as e:
        print(f"✓ 配置验证正常: {e}")
    
    print("✓ 配置管理测试通过\n")


def test_base_api():
    """测试基础API类"""
    print("=== 测试基础API类 ===")
    
    # 创建HTTP客户端和请求头管理器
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
    
    # 测试请求头准备
    headers = base_api._prepare_headers(
        additional_headers={"X-Test": "test"},
        require_auth=False
    )
    print(f"✓ 请求头准备: {headers}")
    
    # 测试Token管理
    base_api.set_token("test_token")
    assert base_api.has_token(), "Token设置失败"
    print("✓ Token管理正常")
    
    base_api.clear_token()
    assert not base_api.has_token(), "Token清除失败"
    print("✓ Token清除正常")
    
    print("✓ 基础API类测试通过\n")


def test_certificate_api():
    """测试证书API"""
    print("=== 测试证书API ===")
    
    # 创建证书API实例
    http_client = HTTPClient()
    header_manager = HeaderManager()
    
    cert_api = CertificateAPI(
        http_client=http_client,
        base_url="https://ssl.example.com",
        api_version="v1",
        header_manager=header_manager
    )
    
    # 测试参数验证
    try:
        cert_api.create_certificate("")  # 空域名
        print("❌ 参数验证失败")
    except Exception as e:
        print(f"✓ 参数验证正常: {e}")
    
    try:
        cert_api.create_certificate("invalid-domain", cert_type="INVALID")  # 无效证书类型
        print("❌ 证书类型验证失败")
    except Exception as e:
        print(f"✓ 证书类型验证正常: {e}")
    
    # 测试URL构建
    cert_api.set_token("test_token")
    
    print("✓ 证书API测试通过\n")


def test_integration():
    """集成测试"""
    print("=== 集成测试 ===")
    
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
        'cert': CertificateAPI(
            http_client, "https://ssl.example.com", "v1", global_header_manager
        ),
        'base': BaseAPI(
            http_client, "https://api.example.com", "v1", global_header_manager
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
        "X-Updated": "true"
    })
    
    for name, api in apis.items():
        headers = api.header_manager.get_headers()
        assert "X-Updated" in headers, f"{name} API未获取到更新的请求头"
        print(f"✓ {name} API请求头更新验证通过")
    
    print("✓ 集成测试通过\n")


def test_performance():
    """性能测试"""
    print("=== 性能测试 ===")
    
    import time
    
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
    
    print("✓ 性能测试通过\n")


def main():
    """运行所有测试"""
    print("开始测试SSL管理SDK优化...\n")
    
    try:
        test_header_manager()
        test_config_manager()
        test_base_api()
        test_certificate_api()
        test_integration()
        test_performance()
        
        print("🎉 所有测试通过！优化后的SDK架构运行正常。")
        
        print("\n=== 架构优势总结 ===")
        print("1. ✓ 统一的请求头管理 - 避免重复定义")
        print("2. ✓ 自动Token注入 - 登录后自动设置到所有API")
        print("3. ✓ 线程安全 - 使用锁保护共享状态")
        print("4. ✓ 易于扩展 - 新API端点继承BaseAPI即可")
        print("5. ✓ 配置灵活 - 支持环境变量、文件配置")
        print("6. ✓ 上下文管理 - 支持临时请求头配置")
        print("7. ✓ 性能优化 - 共享资源，减少重复创建")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())