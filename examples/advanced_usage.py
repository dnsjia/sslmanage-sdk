#!/usr/bin/env python3
"""
SSLManage SDK 2.0 高级使用示例

演示SDK的高级功能，包括自定义服务、插件扩展等。
"""

import asyncio
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from sslmanage import (
    SSLManageClientBuilder, ITokenStorage, IHTTPClient, ILogger,
    LogLevel
)
from sslmanage.models.base import HTTPResponse
from sslmanage.interfaces import IAuthService
from sslmanage.models.auth import UserLoginResponse
from sslmanage.models.user import UserInfo


class RedisTokenStorage(ITokenStorage):
    """Redis令牌存储示例实现"""
    
    def __init__(self):
        # 模拟Redis存储
        self._data = {}
    
    def store_token(
        self, 
        token: str, 
        expires_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """存储令牌"""
        self._data['token'] = token
        self._data['expires_at'] = expires_at.isoformat() if expires_at else None
        self._data['metadata'] = metadata or {}
        print(f"🔴 Redis存储: 令牌已存储")
    
    def get_token(self) -> Optional[str]:
        """获取令牌"""
        if self.is_token_valid():
            return self._data.get('token')
        return None
    
    def remove_token(self) -> None:
        """移除令牌"""
        self._data.clear()
        print(f"🔴 Redis存储: 令牌已删除")
    
    def is_token_valid(self) -> bool:
        """检查令牌是否有效"""
        token = self._data.get('token')
        if not token:
            return False
        
        expires_at_str = self._data.get('expires_at')
        if expires_at_str:
            expires_at = datetime.fromisoformat(expires_at_str)
            return datetime.now(timezone.utc) < expires_at
        
        return True
    
    def get_token_metadata(self) -> Optional[Dict[str, Any]]:
        """获取令牌元数据"""
        return self._data.get('metadata', {}).copy()
    
    def store_refresh_token(self, refresh_token: str) -> None:
        """存储刷新令牌"""
        self._data['refresh_token'] = refresh_token
    
    def get_refresh_token(self) -> Optional[str]:
        """获取刷新令牌"""
        return self._data.get('refresh_token')


class LoggingHTTPClient(IHTTPClient):
    """带日志的HTTP客户端装饰器"""
    
    def __init__(self, wrapped_client: IHTTPClient, logger: ILogger):
        self.wrapped_client = wrapped_client
        self.logger = logger
    
    async def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        json: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None,
        **kwargs
    ) -> HTTPResponse:
        """发送HTTP请求（带日志）"""
        self.logger.info(f"🌐 发送 {method} 请求到: {url}")
        
        if headers:
            self.logger.debug(f"📋 请求头: {headers}")
        if json:
            self.logger.debug(f"📦 JSON数据: {json}")
        
        try:
            response = await self.wrapped_client.request(
                method, url, headers=headers, params=params,
                data=data, json=json, timeout=timeout, **kwargs
            )
            
            self.logger.info(f"✅ 收到响应: HTTP {response.status_code}")
            return response
            
        except Exception as e:
            self.logger.error(f"❌ 请求失败: {e}")
            raise
    
    async def get(self, url: str, **kwargs) -> HTTPResponse:
        return await self.request("GET", url, **kwargs)
    
    async def post(self, url: str, **kwargs) -> HTTPResponse:
        return await self.request("POST", url, **kwargs)
    
    async def put(self, url: str, **kwargs) -> HTTPResponse:
        return await self.request("PUT", url, **kwargs)
    
    async def delete(self, url: str, **kwargs) -> HTTPResponse:
        return await self.request("DELETE", url, **kwargs)
    
    def close(self) -> None:
        return self.wrapped_client.close()
    
    def set_default_headers(self, headers: Dict[str, str]) -> None:
        return self.wrapped_client.set_default_headers(headers)
    
    def set_auth_token(self, token: str) -> None:
        self.logger.info(f"🔐 设置认证令牌")
        return self.wrapped_client.set_auth_token(token)


class MockAuthService(IAuthService):
    """模拟认证服务（用于测试）"""
    
    def __init__(self, logger: ILogger):
        self.logger = logger
        self._valid_users = {
            "admin": "password123",
            "user": "userpass",
            "demo": "demo123"
        }
    
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        """模拟登录"""
        self.logger.info(f"🔐 尝试登录用户: {username}")
        
        # 模拟网络延迟
        await asyncio.sleep(0.1)
        
        if username in self._valid_users and self._valid_users[username] == password:
            self.logger.info(f"✅ 用户 {username} 登录成功")
            return UserLoginResponse.create_success(
                message="登录成功",
                token=f"mock_token_{username}_{datetime.now().timestamp()}",
                expires_in=3600
            )
        else:
            self.logger.warning(f"❌ 用户 {username} 登录失败")
            return UserLoginResponse.create_failure(
                message="用户名或密码错误",
                error_code="INVALID_CREDENTIALS"
            )
    
    async def logout(self, token: Optional[str] = None) -> UserLoginResponse:
        """模拟登出"""
        self.logger.info("🚪 用户登出")
        await asyncio.sleep(0.05)
        return UserLoginResponse.create_success(message="登出成功")
    
    async def refresh_token(self, refresh_token: str) -> UserLoginResponse:
        """模拟令牌刷新"""
        self.logger.info("🔄 刷新访问令牌")
        await asyncio.sleep(0.1)
        return UserLoginResponse.create_success(
            message="令牌刷新成功",
            token=f"refreshed_token_{datetime.now().timestamp()}",
            expires_in=3600
        )
    
    async def get_user_info(self, token: str) -> UserInfo:
        """模拟获取用户信息"""
        self.logger.info("👤 获取用户信息")
        await asyncio.sleep(0.05)
        
        # 从token中提取用户名
        username = "unknown"
        if "admin" in token:
            username = "admin"
        elif "user" in token:
            username = "user"
        elif "demo" in token:
            username = "demo"
        
        return UserInfo(
            username=username,
            email=f"{username}@example.com",
            display_name=f"{username.title()} User",
            created_at="2023-01-01T00:00:00Z",
            last_login_at=datetime.now().isoformat()
        )
    
    def validate_token(self, token: str) -> bool:
        """验证令牌"""
        return token and token.startswith("mock_token_")


async def custom_storage_example():
    """自定义存储示例"""
    print("=== 自定义Redis存储示例 ===")
    
    # 使用自定义Redis存储
    client = (SSLManageClientBuilder()
        .base_url("https://api.example.com")
        .with_custom_service(ITokenStorage, RedisTokenStorage())
        .build())
    
    try:
        # 模拟登录
        print("正在登录...")
        result = await client.login("demo", "demo123")
        
        if result.success:
            print("✅ 登录成功")
            
            # 检查令牌信息
            token_info = client.get_token_info()
            print(f"📋 令牌信息: {token_info}")
            
        await client.logout()
        
    finally:
        client.close()


async def logging_middleware_example():
    """HTTP日志中间件示例"""
    print("\n=== HTTP日志中间件示例 ===")
    
    from sslmanage.core import AsyncHTTPClient, Logger
    
    # 创建日志记录器
    logger = Logger("http_client", LogLevel.DEBUG)
    
    # 创建带日志的HTTP客户端
    base_http_client = AsyncHTTPClient()
    logging_http_client = LoggingHTTPClient(base_http_client, logger)
    
    # 使用自定义HTTP客户端
    client = (SSLManageClientBuilder()
        .base_url("https://api.example.com")
        .with_custom_service(IHTTPClient, logging_http_client)
        .build())
    
    try:
        print("发送请求（将显示详细日志）...")
        result = await client.login("demo", "demo123")
        
        if result.success:
            print("✅ 登录成功")
            
        await client.logout()
        
    finally:
        client.close()


async def mock_service_example():
    """模拟服务示例"""
    print("\n=== 模拟认证服务示例 ===")
    
    from sslmanage.core import Logger
    
    # 创建模拟认证服务
    logger = Logger("mock_auth", LogLevel.INFO)
    mock_auth = MockAuthService(logger)
    
    # 使用模拟服务
    client = (SSLManageClientBuilder()
        .base_url("https://mock-api.com")
        .with_custom_service(IAuthService, mock_auth)
        .build())
    
    try:
        # 测试不同的登录场景
        test_users = [
            ("admin", "password123", True),
            ("user", "userpass", True),
            ("demo", "demo123", True),
            ("invalid", "wrong", False),
        ]
        
        for username, password, should_succeed in test_users:
            print(f"\n测试用户: {username}")
            result = await client.login(username, password)
            
            if result.success == should_succeed:
                print(f"✅ 预期结果: {result.message}")
                
                if result.success:
                    # 获取用户信息
                    user_info = await client.get_user_info()
                    print(f"👤 用户信息: {user_info.username} ({user_info.email})")
                    
                    await client.logout()
            else:
                print(f"❌ 意外结果: {result.message}")
        
    finally:
        client.close()


async def configuration_example():
    """高级配置示例"""
    print("\n=== 高级配置示例 ===")
    
    # 创建复杂配置
    config = {
        "api": {
            "base_url": "https://api.example.com",
            "version": "v2",
            "timeout": 45,
            "max_retries": 5
        },
        "security": {
            "encryption_algorithm": "AES-256-GCM",
            "token_expiry": 7200,
            "auto_refresh": True
        },
        "logging": {
            "level": "DEBUG",
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        },
        "storage": {
            "type": "file",
            "file_path": "~/.sslmanage/tokens.json"
        }
    }
    
    # 使用配置创建客户端
    client = (SSLManageClientBuilder()
        .base_url(config["api"]["base_url"])
        .config_from_dict(config)
        .build())
    
    print("配置详情:")
    for section in ["api", "security", "logging", "storage"]:
        print(f"  [{section}]")
        section_config = client.get_config(section, {})
        for key, value in section_config.items():
            print(f"    {key}: {value}")
    
    # 动态修改配置
    print("\n动态修改配置...")
    client.configure("api.timeout", 60)
    client.configure("logging.level", "INFO")
    
    print("修改后的配置:")
    print(f"  api.timeout: {client.get_config('api.timeout')}")
    print(f"  logging.level: {client.get_config('logging.level')}")
    
    client.close()


async def main():
    """主函数"""
    print("🚀 SSLManage SDK 2.0 高级使用示例")
    print("=" * 50)
    
    # 运行高级示例
    await custom_storage_example()
    await logging_middleware_example()
    await mock_service_example()
    await configuration_example()
    
    print("\n✅ 所有高级示例执行完成")


if __name__ == "__main__":
    asyncio.run(main())