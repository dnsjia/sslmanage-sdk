"""
SDK配置管理

提供统一的配置管理功能，支持：
- 全局默认配置
- 环境变量配置
- 运行时配置修改
- 配置验证
"""

import os
import logging
from typing import Dict, Any, Optional, Union
from dataclasses import dataclass, field

from sslmanage.utils.validators import URLValidator


@dataclass
class SDKConfig:
    """
    SDK配置类

    集中管理所有SDK配置项
    """
    
    # API相关配置
    base_url: Optional[str] = None
    api_version: str = "v1"
    timeout: int = 10
    max_retries: int = 3
    
    # 请求头配置
    user_agent: str = "sslmanage-python-sdk"
    default_headers: Dict[str, str] = field(default_factory=lambda: {
        "Content-Type": "application/json"
    })
    
    # 日志配置
    log_level: str = "INFO"
    log_format: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # 安全配置
    verify_ssl: bool = True
    require_https: bool = True
    
    # 性能配置
    connection_pool_size: int = 10
    connection_pool_maxsize: int = 20
    
    # 重试配置
    retry_backoff_factor: float = 0.5
    retry_status_codes: tuple = (429, 500, 502, 503, 504)
    
    # Token配置
    token_auto_refresh: bool = False
    token_refresh_threshold: int = 300  # 5分钟
    
    def __post_init__(self):
        """初始化后的验证和设置"""
        self._load_from_env()
        self._validate_config()
    
    def _load_from_env(self):
        """从环境变量加载配置"""
        # API配置
        if os.getenv("SSLMANAGE_BASE_URL"):
            self.base_url = os.getenv("SSLMANAGE_BASE_URL")
        
        if os.getenv("SSLMANAGE_API_VERSION"):
            self.api_version = os.getenv("SSLMANAGE_API_VERSION")
        
        if os.getenv("SSLMANAGE_TIMEOUT"):
            try:
                self.timeout = int(os.getenv("SSLMANAGE_TIMEOUT"))
            except ValueError:
                pass
        
        if os.getenv("SSLMANAGE_MAX_RETRIES"):
            try:
                self.max_retries = int(os.getenv("SSLMANAGE_MAX_RETRIES"))
            except ValueError:
                pass
        
        # 请求头配置
        if os.getenv("SSLMANAGE_USER_AGENT"):
            self.user_agent = os.getenv("SSLMANAGE_USER_AGENT")
        
        # 日志配置
        if os.getenv("SSLMANAGE_LOG_LEVEL"):
            self.log_level = os.getenv("SSLMANAGE_LOG_LEVEL").upper()
        
        # 安全配置
        if os.getenv("SSLMANAGE_VERIFY_SSL"):
            self.verify_ssl = os.getenv("SSLMANAGE_VERIFY_SSL").lower() in ("true", "1", "yes")
        
        if os.getenv("SSLMANAGE_REQUIRE_HTTPS"):
            self.require_https = os.getenv("SSLMANAGE_REQUIRE_HTTPS").lower() in ("true", "1", "yes")
    
    def _validate_config(self):
        """验证配置的有效性"""
        # 验证base_url
        if self.base_url:
            if not URLValidator.validate_url(self.base_url, require_https=self.require_https):
                raise ValueError(f"无效的base_url: {self.base_url}")
        
        # 验证超时设置
        if self.timeout <= 0:
            raise ValueError("timeout必须大于0")
        
        if self.max_retries < 0:
            raise ValueError("max_retries不能为负数")
        
        # 验证日志级别
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            raise ValueError(f"无效的日志级别: {self.log_level}")
        
        # 验证连接池配置
        if self.connection_pool_size <= 0:
            raise ValueError("connection_pool_size必须大于0")
        
        if self.connection_pool_maxsize < self.connection_pool_size:
            raise ValueError("connection_pool_maxsize不能小于connection_pool_size")
    
    def update(self, **kwargs):
        """更新配置"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
            else:
                raise ValueError(f"未知的配置项: {key}")
        
        # 重新验证配置
        self._validate_config()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'base_url': self.base_url,
            'api_version': self.api_version,
            'timeout': self.timeout,
            'max_retries': self.max_retries,
            'user_agent': self.user_agent,
            'default_headers': self.default_headers.copy(),
            'log_level': self.log_level,
            'log_format': self.log_format,
            'verify_ssl': self.verify_ssl,
            'require_https': self.require_https,
            'connection_pool_size': self.connection_pool_size,
            'connection_pool_maxsize': self.connection_pool_maxsize,
            'retry_backoff_factor': self.retry_backoff_factor,
            'retry_status_codes': self.retry_status_codes,
            'token_auto_refresh': self.token_auto_refresh,
            'token_refresh_threshold': self.token_refresh_threshold
        }


class ConfigManager:
    """
    配置管理器

    提供全局配置管理功能
    """
    
    _instance: Optional['ConfigManager'] = None
    _config: Optional[SDKConfig] = None
    
    def __new__(cls) -> 'ConfigManager':
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化配置管理器"""
        if self._config is None:
            self._config = SDKConfig()
    
    @property
    def config(self) -> SDKConfig:
        """获取当前配置"""
        return self._config
    
    def load_config(self, config: Union[SDKConfig, Dict[str, Any]]) -> None:
        """
        加载配置

        Args:
            config: 配置对象或配置字典
        """
        if isinstance(config, dict):
            self._config = SDKConfig(**config)
        elif isinstance(config, SDKConfig):
            self._config = config
        else:
            raise TypeError("config必须是SDKConfig实例或字典")
    
    def update_config(self, **kwargs) -> None:
        """
        更新配置

        Args:
            **kwargs: 要更新的配置项
        """
        self._config.update(**kwargs)
    
    def reset_config(self) -> None:
        """重置为默认配置"""
        self._config = SDKConfig()
    
    def get_headers_config(self) -> Dict[str, str]:
        """获取请求头配置"""
        headers = self._config.default_headers.copy()
        headers["User-Agent"] = self._config.user_agent
        return headers
    
    def get_http_config(self) -> Dict[str, Any]:
        """获取HTTP客户端配置"""
        return {
            'timeout': self._config.timeout,
            'max_retries': self._config.max_retries,
            'verify': self._config.verify_ssl,
            'pool_connections': self._config.connection_pool_size,
            'pool_maxsize': self._config.connection_pool_maxsize
        }
    
    def get_logger_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return {
            'level': getattr(logging, self._config.log_level),
            'format': self._config.log_format
        }
    
    def setup_logging(self, logger_name: str = None) -> logging.Logger:
        """
        设置日志记录器

        Args:
            logger_name: 日志记录器名称

        Returns:
            logging.Logger: 配置好的日志记录器
        """
        logger = logging.getLogger(logger_name or __name__)
        
        # 清除现有的处理器
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # 设置日志级别
        logger.setLevel(getattr(logging, self._config.log_level))
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, self._config.log_level))
        
        # 设置格式
        formatter = logging.Formatter(self._config.log_format)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        logger.addHandler(console_handler)
        
        return logger
    
    def validate_environment(self) -> Dict[str, Any]:
        """
        验证运行环境

        Returns:
            Dict[str, Any]: 环境检查结果
        """
        checks = {
            "base_url_configured": self._config.base_url is not None,
            "ssl_enabled": self._config.verify_ssl,
            "https_required": self._config.require_https,
            "retry_enabled": self._config.max_retries > 0,
            "valid_log_level": self._config.log_level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        }
        
        # 检查网络相关环境变量
        proxy_vars = ["HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY"]
        proxy_config = {var: os.getenv(var) for var in proxy_vars if os.getenv(var)}
        if proxy_config:
            checks["proxy_configured"] = True
            checks["proxy_config"] = proxy_config
        else:
            checks["proxy_configured"] = False
        
        return checks


# 全局配置管理器实例
config_manager = ConfigManager()

# 便捷函数
def get_config() -> SDKConfig:
    """获取当前配置"""
    return config_manager.config

def update_config(**kwargs) -> None:
    """更新配置"""
    config_manager.update_config(**kwargs)

def setup_logging(logger_name: str = None) -> logging.Logger:
    """设置日志记录器"""
    return config_manager.setup_logging(logger_name)

def load_config_from_file(file_path: str) -> None:
    """
    从文件加载配置（JSON格式）

    Args:
        file_path: 配置文件路径
    """
    import json
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        config_manager.load_config(config_data)
    except FileNotFoundError:
        raise FileNotFoundError(f"配置文件不存在: {file_path}")
    except json.JSONDecodeError as e:
        raise ValueError(f"配置文件格式错误: {e}")

def save_config_to_file(file_path: str) -> None:
    """
    保存配置到文件（JSON格式）

    Args:
        file_path: 配置文件路径
    """
    import json
    
    config_data = config_manager.config.to_dict()
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)