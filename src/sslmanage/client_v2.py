"""
SSL管理SDK主客户端 - 重构版本

基于接口抽象和依赖注入的新架构实现。
"""

import asyncio
from typing import Optional, Dict, Any, Union

from .interfaces import IAuthService, IConfiguration, ILogger, ITokenStorage
from .core.service_container import ServiceContainer, get_container
from .core import Configuration, Logger
from .models.auth import UserLoginResponse
from .models.user import UserInfo
from .exceptions import ConfigurationError, AuthenticationError

__version__ = "2.0.0"


class SSLManageClient:
    """
    SSL管理SDK主客户端类 - 重构版本
    
    特性：
    - 基于接口抽象，支持依赖注入
    - 异步支持，提高性能
    - 可扩展的插件架构
    - 完善的配置管理
    - 统一的错误处理
    """
    
    def __init__(
        self,
        base_url: str,
        config: Optional[Union[Dict[str, Any], IConfiguration]] = None,
        container: Optional[ServiceContainer] = None
    ):
        """
        初始化SSL管理客户端
        
        Args:
            base_url: API基础URL
            config: 配置对象或配置字典
            container: 服务容器（可选）
        """
        # 设置服务容器
        if container:
            self._container = container
        else:
            self._container = get_container()
        
        # 配置管理
        if isinstance(config, dict):
            config_obj = Configuration(config)
        elif config is None:
            config_obj = Configuration()
        else:
            config_obj = config
        
        # 设置基础URL
        config_obj.set("api.base_url", base_url)
        
        # 验证配置
        config_obj.validate()
        
        # 注册配置到容器
        self._container.register(IConfiguration, config_obj)
        
        # 获取服务
        self._config = self._container.get(IConfiguration)
        self._logger = self._container.get(ILogger)
        self._auth_service = self._container.get(IAuthService)
        self._token_storage = self._container.get(ITokenStorage)
        
        self._logger.info(f"SSL管理客户端初始化完成，版本: {__version__}")
    
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
            **kwargs: 扩展参数
            
        Returns:
            UserLoginResponse: 登录结果
        """
        return await self._auth_service.login(username, password, **kwargs)
    
    async def logout(self) -> UserLoginResponse:
        """
        用户登出
        
        Returns:
            UserLoginResponse: 登出结果
        """
        return await self._auth_service.logout()
    
    async def get_user_info(self) -> UserInfo:
        """
        获取用户信息
        
        Returns:
            UserInfo: 用户信息
            
        Raises:
            AuthenticationError: 未认证或认证失效
        """
        token = self._token_storage.get_token()
        if not token:
            raise AuthenticationError("用户未登录")
        
        return await self._auth_service.get_user_info(token)
    
    def is_authenticated(self) -> bool:
        """
        检查用户是否已认证
        
        Returns:
            bool: 是否已认证
        """
        return self._token_storage.is_token_valid()
    
    async def refresh_token(self) -> UserLoginResponse:
        """
        刷新访问令牌
        
        Returns:
            UserLoginResponse: 刷新结果
            
        Raises:
            AuthenticationError: 没有刷新令牌
        """
        refresh_token = self._token_storage.get_refresh_token()
        if not refresh_token:
            raise AuthenticationError("没有可用的刷新令牌")
        
        return await self._auth_service.refresh_token(refresh_token)
    
    def get_token_info(self) -> Dict[str, Any]:
        """
        获取令牌信息
        
        Returns:
            Dict[str, Any]: 令牌信息
        """
        if not self.is_authenticated():
            return {"authenticated": False, "message": "未登录"}
        
        metadata = self._token_storage.get_token_metadata()
        return {
            "authenticated": True,
            "metadata": metadata or {},
            "storage_type": type(self._token_storage).__name__
        }
    
    def configure(self, key: str, value: Any) -> None:
        """
        设置配置
        
        Args:
            key: 配置键
            value: 配置值
        """
        self._config.set(key, value)
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """
        获取配置
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        return self._config.get(key, default)
    
    def load_config_from_file(self, file_path: str) -> None:
        """
        从文件加载配置
        
        Args:
            file_path: 配置文件路径
        """
        self._config.load_from_file(file_path)
    
    def load_config_from_env(self, prefix: str = "SSLMANAGE_") -> None:
        """
        从环境变量加载配置
        
        Args:
            prefix: 环境变量前缀
        """
        self._config.load_from_env(prefix)
    
    def get_container(self) -> ServiceContainer:
        """
        获取服务容器
        
        Returns:
            ServiceContainer: 服务容器实例
        """
        return self._container
    
    def close(self) -> None:
        """关闭客户端，清理资源"""
        # 清理令牌
        if self.is_authenticated():
            # 在同步上下文中运行异步登出
            try:
                asyncio.run(self.logout())
            except RuntimeError:
                # 如果已经在事件循环中，创建任务
                asyncio.create_task(self.logout())
        
        self._logger.info("SSL管理客户端已关闭")
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.logout()
    
    def __enter__(self):
        """同步上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """同步上下文管理器退出"""
        self.close()


class SSLManageClientBuilder:
    """SSL管理客户端构建器"""
    
    def __init__(self):
        self._base_url: Optional[str] = None
        self._config: Dict[str, Any] = {}
        self._container = ServiceContainer()
        self._container.create_default_services()
    
    def base_url(self, url: str) -> 'SSLManageClientBuilder':
        """设置基础URL"""
        self._base_url = url
        return self
    
    def config(self, key: str, value: Any) -> 'SSLManageClientBuilder':
        """设置配置"""
        self._config[key] = value
        return self
    
    def config_from_dict(self, config_dict: Dict[str, Any]) -> 'SSLManageClientBuilder':
        """从字典设置配置"""
        self._config.update(config_dict)
        return self
    
    def config_from_file(self, file_path: str) -> 'SSLManageClientBuilder':
        """从文件设置配置"""
        temp_config = Configuration()
        temp_config.load_from_file(file_path)
        self._config.update(temp_config.to_dict())
        return self
    
    def config_from_env(self, prefix: str = "SSLMANAGE_") -> 'SSLManageClientBuilder':
        """从环境变量设置配置"""
        temp_config = Configuration()
        temp_config.load_from_env(prefix)
        self._config.update(temp_config.to_dict())
        return self
    
    def with_custom_service(self, interface_type, implementation) -> 'SSLManageClientBuilder':
        """注册自定义服务"""
        self._container.register(interface_type, implementation)
        return self
    
    def build(self) -> SSLManageClient:
        """构建客户端实例"""
        if not self._base_url:
            raise ConfigurationError("必须设置base_url")
        
        return SSLManageClient(
            base_url=self._base_url,
            config=self._config,
            container=self._container
        )