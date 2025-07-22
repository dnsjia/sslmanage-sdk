"""
配置管理实现

提供配置管理的具体实现，支持文件、环境变量等多种配置源。
"""

import os
import json
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

from ..interfaces import IConfiguration
from ..exceptions import ConfigurationError


class Configuration(IConfiguration):
    """配置管理实现类"""
    
    def __init__(self, config_data: Optional[Dict[str, Any]] = None):
        """
        初始化配置管理器
        
        Args:
            config_data: 初始配置数据
        """
        self._config: Dict[str, Any] = config_data or {}
        self._defaults = self._get_default_config()
        
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "api": {
                "version": "v1",
                "timeout": 10,
                "max_retries": 3,
                "base_url": "",
            },
            "security": {
                "encryption_algorithm": "AES-256-GCM",
                "token_expiry": 3600,
                "auto_refresh": True,
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file": None,
            },
            "storage": {
                "type": "memory",  # memory, file, redis
                "file_path": None,
                "redis_url": None,
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值，支持点分隔的键路径"""
        keys = key.split('.')
        current = self._config
        
        # 先从用户配置中查找
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                # 从默认配置中查找
                current = self._defaults
                for k in keys:
                    if isinstance(current, dict) and k in current:
                        current = current[k]
                    else:
                        return default
                break
        
        return current if current is not None else default
    
    def set(self, key: str, value: Any) -> None:
        """设置配置值，支持点分隔的键路径"""
        keys = key.split('.')
        current = self._config
        
        # 创建嵌套字典结构
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """获取配置段"""
        section_data = self.get(section, {})
        if not isinstance(section_data, dict):
            raise ConfigurationError(f"配置段 '{section}' 不是字典类型")
        return section_data
    
    def has(self, key: str) -> bool:
        """检查配置键是否存在"""
        try:
            self.get(key)
            return True
        except:
            return False
    
    def load_from_file(self, file_path: str) -> None:
        """从文件加载配置"""
        path = Path(file_path)
        
        if not path.exists():
            raise ConfigurationError(f"配置文件不存在: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                if path.suffix.lower() == '.json':
                    config_data = json.load(f)
                elif path.suffix.lower() in ['.yml', '.yaml']:
                    config_data = yaml.safe_load(f)
                else:
                    raise ConfigurationError(f"不支持的配置文件格式: {path.suffix}")
                
            self._config.update(config_data)
            
        except Exception as e:
            raise ConfigurationError(f"加载配置文件失败: {e}")
    
    def load_from_env(self, prefix: str = "SSLMANAGE_") -> None:
        """从环境变量加载配置"""
        for key, value in os.environ.items():
            if key.startswith(prefix):
                config_key = key[len(prefix):].lower().replace('_', '.')
                
                # 尝试转换数据类型
                converted_value = self._convert_env_value(value)
                self.set(config_key, converted_value)
    
    def _convert_env_value(self, value: str) -> Any:
        """转换环境变量值的数据类型"""
        # 布尔值
        if value.lower() in ['true', 'false']:
            return value.lower() == 'true'
        
        # 数字
        try:
            if '.' in value:
                return float(value)
            else:
                return int(value)
        except ValueError:
            pass
        
        # JSON
        try:
            return json.loads(value)
        except (json.JSONDecodeError, ValueError):
            pass
        
        # 字符串
        return value
    
    def validate(self) -> bool:
        """验证配置"""
        required_keys = [
            "api.base_url",
        ]
        
        for key in required_keys:
            if not self.get(key):
                raise ConfigurationError(f"必需的配置项缺失: {key}")
        
        # 验证URL格式
        base_url = self.get("api.base_url")
        if base_url and not base_url.startswith(('http://', 'https://')):
            raise ConfigurationError("api.base_url 必须以 http:// 或 https:// 开头")
        
        # 验证超时时间
        timeout = self.get("api.timeout")
        if timeout and (not isinstance(timeout, int) or timeout <= 0):
            raise ConfigurationError("api.timeout 必须是正整数")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """导出配置为字典"""
        # 合并默认配置和用户配置
        result = self._defaults.copy()
        self._deep_update(result, self._config)
        return result
    
    def _deep_update(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """深度更新字典"""
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._deep_update(target[key], value)
            else:
                target[key] = value