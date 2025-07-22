#!/usr/bin/env python3
"""
SSLManage SDK 2.0 基本使用示例

演示如何使用重构后的SDK进行用户认证和管理。
"""

import asyncio
import logging
from sslmanage import SSLManageClient, SSLManageClientBuilder
from sslmanage.exceptions import AuthenticationError, NetworkError


async def basic_example():
    """基本使用示例"""
    print("=== 基本使用示例 ===")
    
    # 创建客户端
    client = SSLManageClient("https://your-api.com")
    
    try:
        # 用户登录
        print("正在登录...")
        result = await client.login("demo_user", "demo_password")
        
        if result.success:
            print(f"✅ 登录成功: {result.message}")
            
            # 检查认证状态
            if client.is_authenticated():
                print("✅ 用户已认证")
                
                # 获取令牌信息
                token_info = client.get_token_info()
                print(f"📋 令牌信息: {token_info}")
                
                # 获取用户信息
                try:
                    user_info = await client.get_user_info()
                    print(f"👤 用户信息: {user_info.username}")
                except AuthenticationError as e:
                    print(f"❌ 获取用户信息失败: {e.message}")
            
            # 登出
            print("正在登出...")
            logout_result = await client.logout()
            print(f"✅ 登出结果: {logout_result.message}")
        else:
            print(f"❌ 登录失败: {result.message}")
            
    except NetworkError as e:
        print(f"❌ 网络错误: {e.message}")
    except Exception as e:
        print(f"❌ 未知错误: {e}")
    finally:
        client.close()


async def builder_example():
    """构建器模式示例"""
    print("\n=== 构建器模式示例 ===")
    
    # 使用构建器创建客户端
    client = (SSLManageClientBuilder()
        .base_url("https://your-api.com")
        .config("api.timeout", 30)
        .config("api.max_retries", 5)
        .config("logging.level", "DEBUG")
        .build())
    
    try:
        # 配置日志
        logging.basicConfig(level=logging.DEBUG)
        
        print("客户端配置:")
        print(f"  - 超时时间: {client.get_config('api.timeout')}秒")
        print(f"  - 最大重试: {client.get_config('api.max_retries')}次")
        print(f"  - 日志级别: {client.get_config('logging.level')}")
        
        # 尝试登录（模拟）
        print("\n正在尝试登录...")
        result = await client.login("demo_user", "demo_password")
        
        if result.success:
            print("✅ 登录成功")
        else:
            print(f"❌ 登录失败: {result.message}")
            
    except Exception as e:
        print(f"❌ 错误: {e}")
    finally:
        client.close()


async def context_manager_example():
    """上下文管理器示例"""
    print("\n=== 上下文管理器示例 ===")
    
    # 使用异步上下文管理器
    async with SSLManageClient("https://your-api.com") as client:
        print("✅ 客户端已创建，将自动清理资源")
        
        # 配置客户端
        client.configure("api.timeout", 15)
        
        try:
            result = await client.login("demo_user", "demo_password")
            if result.success:
                print("✅ 登录成功")
                
                # 获取配置信息
                timeout = client.get_config("api.timeout")
                print(f"📋 当前超时配置: {timeout}秒")
            else:
                print(f"❌ 登录失败: {result.message}")
                
        except Exception as e:
            print(f"❌ 操作失败: {e}")
    
    print("✅ 资源已自动清理")


def config_example():
    """配置管理示例"""
    print("\n=== 配置管理示例 ===")
    
    # 创建配置文件示例
    config_data = {
        "api": {
            "base_url": "https://your-api.com",
            "version": "v1",
            "timeout": 30,
            "max_retries": 3
        },
        "security": {
            "encryption_algorithm": "AES-256-GCM",
            "token_expiry": 7200
        },
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s - %(levelname)s - %(message)s"
        }
    }
    
    # 使用配置字典创建客户端
    client = SSLManageClient(
        base_url="https://your-api.com",
        config=config_data
    )
    
    print("配置信息:")
    print(f"  - API版本: {client.get_config('api.version')}")
    print(f"  - 超时时间: {client.get_config('api.timeout')}秒")
    print(f"  - 加密算法: {client.get_config('security.encryption_algorithm')}")
    print(f"  - 令牌过期: {client.get_config('security.token_expiry')}秒")
    
    # 动态修改配置
    client.configure("api.timeout", 60)
    print(f"  - 修改后的超时时间: {client.get_config('api.timeout')}秒")
    
    client.close()


async def error_handling_example():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    client = SSLManageClient("https://invalid-api.com")
    
    try:
        # 尝试连接到无效的API
        result = await client.login("user", "password")
        
    except NetworkError as e:
        print(f"🌐 网络错误: {e.message}")
        print(f"   错误代码: {e.error_code}")
        
    except AuthenticationError as e:
        print(f"🔐 认证错误: {e.message}")
        print(f"   错误代码: {e.error_code}")
        
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        
    finally:
        client.close()


async def main():
    """主函数"""
    print("🚀 SSLManage SDK 2.0 示例程序")
    print("=" * 50)
    
    # 运行各种示例
    await basic_example()
    await builder_example()
    await context_manager_example()
    config_example()
    await error_handling_example()
    
    print("\n✅ 所有示例执行完成")


if __name__ == "__main__":
    # 运行异步主函数
    asyncio.run(main())