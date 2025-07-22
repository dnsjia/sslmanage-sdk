"""
用户相关数据模型

定义用户信息相关的数据结构。
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class UserInfo:
    """
    用户信息模型

    Attributes:
        user_id: 用户ID
        username: 用户名
        email: 邮箱地址
        phone: 手机号码
        created_at: 创建时间
        last_login: 最后登录时间
        status: 用户状态
    """
    user_id: str
    username: str
    email: Optional[str] = None
    phone: Optional[str] = None
    created_at: Optional[str] = None
    last_login: Optional[str] = None
    status: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserInfo':
        """从字典创建UserInfo实例"""
        return cls(
            user_id=str(data.get('user_id', '')),
            username=data.get('username', ''),
            email=data.get('email'),
            phone=data.get('phone'),
            created_at=data.get('created_at'),
            last_login=data.get('last_login'),
            status=data.get('status')
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at,
            "last_login": self.last_login,
            "status": self.status
        }
