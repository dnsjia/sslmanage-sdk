"""
SSL管理SDK使用示例

演示SDK的基本使用方法和最佳实践。
"""

import logging
import asyncio
import os
import sys
from pathlib import Path
from typing import Optional

# 获取当前文件的绝对路径并添加src目录到Python路径
current_file = Path(__file__).resolve()
PROJECT_ROOT = current_file.parent.parent
src_path = PROJECT_ROOT / 'src'
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# 现在可以正确导入模块
from sslmanage.client import SSLManageClient
from sslmanage.exceptions import (
    AuthenticationError,
    NetworkError,
    APIException,
    ValidationError
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('sslmanage_sdk.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

class SSLClientDemo:
    """SSL客户端演示类"""
    
    def __init__(self, base_url: str = "https://ssl.dnsjia.com"):
        self.base_url = base_url
        self.client: Optional[SSLManageClient] = None
    
    def basic_usage_demo(self) -> None:
        """基本使用示例"""
        print("=== SSL管理SDK基本使用示例 ===")
        
        try:
            # 使用上下文管理器，确保资源自动清理
            with SSLManageClient(
                base_url=self.base_url,
                timeout=15,
                max_retries=3
            ) as client:
                
                print(f"\n客户端信息: {client}")
                
                # 获取用户输入
                username = self._get_user_input("用户名")
                password = self._get_user_input("密码", is_password=True)
                
                if not username or not password:
                    print("❌ 用户名和密码不能为空")
                    return
                
                # 用户登录
                self._demo_login(client, username, password)
                
                if client.is_authenticated:
                    # 展示Token信息
                    self._demo_token_info(client)
                    
                    # 获取用户信息
                    self._demo_get_user_info(client)
                    
                    # 用户登出
                    self._demo_logout(client)
                
        except ValidationError as e:
            logger.error(f"参数验证错误: {e}")
            print(f"❌ 参数验证错误: {e}")
        except NetworkError as e:
            logger.error(f"网络错误: {e}")
            print(f"❌ 网络错误: {e}")
        except Exception as e:
            logger.error(f"未知错误: {e}")
            print(f"❌ 未知错误: {e}")
    
    def _get_user_input(self, prompt: str, is_password: bool = False) -> str:
        """获取用户输入"""
        try:
            if is_password:
                import getpass
                return getpass.getpass(f"请输入{prompt}: ")
            else:
                return input(f"请输入{prompt}: ").strip()
        except KeyboardInterrupt:
            print("\n用户取消操作")
            return ""
    
    def _demo_login(self, client: SSLManageClient, username: str, password: str) -> None:
        """演示登录功能"""
        print("\n1. 用户登录")
        try:
            login_result = client.login(username, password)
            print(f"登录结果: {login_result.to_dict()}")
            
            if login_result.success:
                print("✅ 登录成功!")
            else:
                print("❌ 登录失败!")
                
        except AuthenticationError as e:
            print(f"❌ 认证错误: {e}")
        except Exception as e:
            print(f"❌ 登录异常: {e}")
    
    def _demo_token_info(self, client: SSLManageClient) -> None:
        """演示Token信息获取"""
        print(f"\n2. 认证状态: {'✅ 已认证' if client.is_authenticated else '❌ 未认证'}")
        
        token_info = client.token_info
        if token_info.get("authenticated"):
            expires_in = token_info.get("expires_in", 0)
            print(f"Token剩余时间: {expires_in}秒")
        else:
            print("Token信息: 未登录")
    
    def _demo_get_user_info(self, client: SSLManageClient) -> None:
        """演示获取用户信息"""
        print("\n3. 获取用户信息")
        try:
            user_info = client.get_user_info()
            print(f"✅ 用户信息: {user_info.to_dict()}")
        except AuthenticationError as e:
            print(f"❌ 认证错误: {e}")
        except APIException as e:
            print(f"❌ API错误: {e}")
        except Exception as e:
            print(f"❌ 获取用户信息失败: {e}")
    
    def _demo_logout(self, client: SSLManageClient) -> None:
        """演示登出功能"""
        print("\n4. 用户登出")
        try:
            logout_result = client.logout()
            print(f"✅ 登出结果: {logout_result.to_dict()}")
        except Exception as e:
            print(f"❌ 登出异常: {e}")


def session_context_demo():
    """会话上下文管理器使用示例"""
    print("\n=== 会话上下文管理器使用示例 ===")
    
    try:
        client = SSLManageClient(base_url="https://ssl.dnsjia.com")
        
        # 使用会话上下文管理器
        with client.session():
            print("✅ 进入会话上下文")
            
            # 在这里可以进行登录和其他操作
            # login_result = client.login("username", "password")
            # if login_result.success:
            #     user_info = client.get_user_info()
            #     print(f"用户: {user_info.username}")
            
            print("✅ 会话操作完成")
        
        print("✅ 会话已自动清理")
        
    except Exception as e:
        logger.error(f"会话演示错误: {e}")
        print(f"❌ 会话演示错误: {e}")


def configuration_demo():
    """配置演示"""
    print("\n=== 配置选项演示 ===")
    
    try:
        # 演示各种配置选项
        client = SSLManageClient(
            base_url="https://ssl.dnsjia.com",
            api_version="v1",
            timeout=20,
            max_retries=5,
            logger=logger
        )
        
        print(f"✅ 客户端配置: {client}")
        
    except ValidationError as e:
        print(f"❌ 配置验证失败: {e}")
    except Exception as e:
        print(f"❌ 配置错误: {e}")


def error_handling_demo():
    """错误处理演示"""
    print("\n=== 错误处理演示 ===")
    
    # 演示各种错误情况
    test_cases = [
        ("无效URL", "invalid-url"),
        ("HTTP协议", "http://example.com"),
        ("空URL", ""),
    ]
    
    for desc, url in test_cases:
        try:
            print(f"\n测试 {desc}: {url}")
            client = SSLManageClient(base_url=url)
            print("❌ 应该抛出异常但没有")
        except ValidationError as e:
            print(f"✅ 正确捕获验证错误: {e}")
        except Exception as e:
            print(f"⚠️ 其他错误: {e}")


def main():
    """主函数"""
    print("🚀 SSL管理SDK演示程序启动")
    
    try:
        # 创建演示实例
        demo = SSLClientDemo()
        
        # 运行基本使用演示
        demo.basic_usage_demo()
        
        # 运行其他演示
        # session_context_demo()
        # configuration_demo()
        # error_handling_demo()
        
    except KeyboardInterrupt:
        print("\n👋 用户中断程序")
    except Exception as e:
        logger.error(f"程序异常: {e}")
        print(f"❌ 程序异常: {e}")
    finally:
        print("🎯 演示程序结束")


if __name__ == "__main__":
    main()
