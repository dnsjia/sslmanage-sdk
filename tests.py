"""
SSL管理SDK基本使用示例
"""

import logging
from src.sslmanage import SSLManageClient
from src.sslmanage.exceptions import (
    AuthenticationError,
    NetworkError,
    APIException,
    ValidationError
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def main():
    """基本使用示例"""

    # 初始化SSL管理客户端
    try:
        client = SSLManageClient(
            base_url="https://ssl.dnsjia.com",
            timeout=15,
            max_retries=3
        )

        print("=== SSL管理SDK基本使用示例 ===")

        # 用户登录
        print("\n1. 用户登录")
        username = input("请输入用户名: ").strip()
        password = input("请输入密码: ").strip()

        if not username or not password:
            print("用户名和密码不能为空")
            return

        login_result = client.login(username, password)
        print(f"登录结果: {login_result.to_dict()}")

        if login_result.success:
            print("✅ 登录成功!")

            # 检查认证状态
            print(f"\n2. 认证状态: {'已认证' if client.is_authenticated() else '未认证'}")

            # 获取Token信息
            token_info = client.get_token_info()
            print(f"Token信息: {token_info}")

            # 获取用户信息
            print("\n3. 获取用户信息")
            try:
                user_info = client.get_user_info()
                print(f"用户信息: {user_info.to_dict()}")
            except AuthenticationError as e:
                print(f"❌ 认证错误: {e}")
            except APIException as e:
                print(f"❌ API错误: {e}")

            # 用户登出
            print("\n4. 用户登出")
            logout_result = client.logout()
            print(f"登出结果: {logout_result.to_dict()}")

        else:
            print("❌ 登录失败!")

    except ValidationError as e:
        print(f"❌ 参数验证错误: {e}")
    except NetworkError as e:
        print(f"❌ 网络错误: {e}")
    except Exception as e:
        print(f"❌ 未知错误: {e}")


def context_manager_example():
    """上下文管理器使用示例"""

    print("\n=== 上下文管理器使用示例 ===")

    try:
        with SSLManageClient(base_url="https://ssl.dnsjia.com") as client:
            # 在with块中使用客户端
            print("客户端已初始化")

            # 这里可以进行登录和其他操作
            # login_result = client.login("username", "password")
            # ...

        # 退出with块时会自动清理资源
        print("客户端资源已自动清理")

    except Exception as e:
        print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()
    context_manager_example()
