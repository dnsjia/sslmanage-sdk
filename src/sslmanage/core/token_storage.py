"""
令牌存储实现

提供不同的令牌存储方式：内存、文件等。
"""

import json
import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pathlib import Path

from ..interfaces import ITokenStorage


class MemoryTokenStorage(ITokenStorage):
    """内存令牌存储实现"""
    
    def __init__(self):
        self._token: Optional[str] = None
        self._refresh_token: Optional[str] = None
        self._expires_at: Optional[datetime] = None
        self._metadata: Optional[Dict[str, Any]] = None
    
    def store_token(
        self, 
        token: str, 
        expires_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """存储令牌"""
        self._token = token
        self._expires_at = expires_at
        self._metadata = metadata or {}
    
    def get_token(self) -> Optional[str]:
        """获取令牌"""
        if self.is_token_valid():
            return self._token
        return None
    
    def remove_token(self) -> None:
        """移除令牌"""
        self._token = None
        self._refresh_token = None
        self._expires_at = None
        self._metadata = None
    
    def is_token_valid(self) -> bool:
        """检查令牌是否有效"""
        if not self._token:
            return False
        
        if self._expires_at:
            return datetime.now(timezone.utc) < self._expires_at
        
        return True
    
    def get_token_metadata(self) -> Optional[Dict[str, Any]]:
        """获取令牌元数据"""
        return self._metadata.copy() if self._metadata else None
    
    def store_refresh_token(self, refresh_token: str) -> None:
        """存储刷新令牌"""
        self._refresh_token = refresh_token
    
    def get_refresh_token(self) -> Optional[str]:
        """获取刷新令牌"""
        return self._refresh_token


class FileTokenStorage(ITokenStorage):
    """文件令牌存储实现"""
    
    def __init__(self, file_path: str = "~/.sslmanage/tokens.json"):
        self.file_path = Path(file_path).expanduser()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
    
    def _load_data(self) -> Dict[str, Any]:
        """加载存储数据"""
        if not self.file_path.exists():
            return {}
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # 转换时间字符串为datetime对象
            if 'expires_at' in data and data['expires_at']:
                data['expires_at'] = datetime.fromisoformat(data['expires_at'])
                
            return data
        except (json.JSONDecodeError, ValueError, OSError):
            return {}
    
    def _save_data(self, data: Dict[str, Any]) -> None:
        """保存存储数据"""
        try:
            # 转换datetime对象为字符串
            save_data = data.copy()
            if 'expires_at' in save_data and isinstance(save_data['expires_at'], datetime):
                save_data['expires_at'] = save_data['expires_at'].isoformat()
            
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
                
            # 设置文件权限（仅所有者可读写）
            os.chmod(self.file_path, 0o600)
        except OSError:
            pass  # 忽略文件操作错误
    
    def store_token(
        self, 
        token: str, 
        expires_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """存储令牌"""
        data = {
            'token': token,
            'expires_at': expires_at,
            'metadata': metadata or {},
            'stored_at': datetime.now(timezone.utc).isoformat()
        }
        self._save_data(data)
    
    def get_token(self) -> Optional[str]:
        """获取令牌"""
        if self.is_token_valid():
            data = self._load_data()
            return data.get('token')
        return None
    
    def remove_token(self) -> None:
        """移除令牌"""
        if self.file_path.exists():
            try:
                self.file_path.unlink()
            except OSError:
                pass
    
    def is_token_valid(self) -> bool:
        """检查令牌是否有效"""
        data = self._load_data()
        token = data.get('token')
        
        if not token:
            return False
        
        expires_at = data.get('expires_at')
        if expires_at:
            if isinstance(expires_at, str):
                try:
                    expires_at = datetime.fromisoformat(expires_at)
                except ValueError:
                    return False
            
            return datetime.now(timezone.utc) < expires_at
        
        return True
    
    def get_token_metadata(self) -> Optional[Dict[str, Any]]:
        """获取令牌元数据"""
        data = self._load_data()
        metadata = data.get('metadata')
        return metadata.copy() if metadata else None
    
    def store_refresh_token(self, refresh_token: str) -> None:
        """存储刷新令牌"""
        data = self._load_data()
        data['refresh_token'] = refresh_token
        self._save_data(data)
    
    def get_refresh_token(self) -> Optional[str]:
        """获取刷新令牌"""
        data = self._load_data()
        return data.get('refresh_token')