"""
服务容器

实现依赖注入容器，管理所有服务的生命周期。
"""

from typing import Dict, Any, Type, TypeVar, Optional, Callable
from ..interfaces import (
    IConfiguration, ILogger, IHTTPClient, ICryptoService, 
    ITokenStorage, IAuthService
)

T = TypeVar('T')


class ServiceContainer:
    """服务容器 - 依赖注入实现"""
    
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._factories: Dict[str, Callable] = {}
        self._singletons: Dict[str, bool] = {}
    
    def register(
        self, 
        interface: Type[T], 
        implementation: Any,
        singleton: bool = True
    ) -> None:
        """
        注册服务
        
        Args:
            interface: 接口类型
            implementation: 实现实例或工厂函数
            singleton: 是否单例
        """
        key = self._get_key(interface)
        
        if callable(implementation) and not hasattr(implementation, '__dict__'):
            # 这是一个工厂函数
            self._factories[key] = implementation
        else:
            # 这是一个实例
            self._services[key] = implementation
            
        self._singletons[key] = singleton
    
    def get(self, interface: Type[T]) -> T:
        """
        获取服务实例
        
        Args:
            interface: 接口类型
            
        Returns:
            T: 服务实例
        """
        key = self._get_key(interface)
        
        # 如果已经有实例且是单例，直接返回
        if key in self._services and self._singletons.get(key, True):
            return self._services[key]
        
        # 如果有工厂函数，使用工厂创建
        if key in self._factories:
            instance = self._factories[key](self)
            if self._singletons.get(key, True):
                self._services[key] = instance
            return instance
        
        # 如果有实例但不是单例，创建新实例
        if key in self._services:
            return self._services[key]
        
        raise ValueError(f"未注册的服务: {interface}")
    
    def has(self, interface: Type) -> bool:
        """检查是否注册了指定服务"""
        key = self._get_key(interface)
        return key in self._services or key in self._factories
    
    def remove(self, interface: Type) -> None:
        """移除服务注册"""
        key = self._get_key(interface)
        self._services.pop(key, None)
        self._factories.pop(key, None)
        self._singletons.pop(key, None)
    
    def clear(self) -> None:
        """清空所有注册的服务"""
        self._services.clear()
        self._factories.clear()
        self._singletons.clear()
    
    def _get_key(self, interface: Type) -> str:
        """获取服务键名"""
        return f"{interface.__module__}.{interface.__name__}"
    
    def create_default_services(self) -> None:
        """创建默认服务配置"""
        from .config import Configuration
        from .logger import Logger
        from .http_client import AsyncHTTPClient
        from .crypto_service import CryptoService
        from .token_storage import MemoryTokenStorage
        from .auth_service import AuthService
        
        # 注册默认实现
        self.register(IConfiguration, lambda c: Configuration())
        self.register(ILogger, lambda c: Logger())
        self.register(IHTTPClient, lambda c: AsyncHTTPClient(
            timeout=c.get(IConfiguration).get("api.timeout", 10),
            max_retries=c.get(IConfiguration).get("api.max_retries", 3)
        ))
        self.register(ICryptoService, lambda c: CryptoService())
        self.register(ITokenStorage, lambda c: MemoryTokenStorage())
        self.register(IAuthService, lambda c: AuthService(
            http_client=c.get(IHTTPClient),
            crypto_service=c.get(ICryptoService),
            token_storage=c.get(ITokenStorage),
            config=c.get(IConfiguration),
            logger=c.get(ILogger)
        ))


# 全局服务容器实例
_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    """获取全局服务容器"""
    global _container
    if _container is None:
        _container = ServiceContainer()
        _container.create_default_services()
    return _container


def set_container(container: ServiceContainer) -> None:
    """设置全局服务容器"""
    global _container
    _container = container