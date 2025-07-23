"""
用户相关数据模型

定义用户信息相关的数据结构。
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class UserInfo:
    """
    用户信息模型

    Attributes:
        username: 用户名
        email: 邮箱地址
        phone: 手机号码
        created_at: 创建时间
    """
    username: str
    email: Optional[str] = None
    phone: Optional[str] = None
    created_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserInfo':
        """从字典创建UserInfo实例"""
        return cls(
            username=data.get('username', ''),
            email=data.get('email'),
            phone=data.get('phone'),
            created_at=data.get('createdAt'),
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "username": self.username,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at,
        }
