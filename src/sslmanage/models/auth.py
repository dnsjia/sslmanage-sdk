"""
认证相关数据模型

定义用户认证相关的数据结构。
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from .base import BaseResponse


@dataclass
class UserLoginResponse(BaseResponse):
    """
    用户登录响应结果封装类

    Attributes:
        success: 登录是否成功
        message: 登录结果描述信息
        token: 访问令牌（内部使用，不对外暴露）
        expires_in: Token过期时间（秒）
    """
    token: Optional[str] = None
    expires_in: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """
        将响应结果转换为字典（不包含敏感信息）

        Returns:
            Dict[str, Any]: 包含success和message的字典
        """
        result = super().to_dict()
        # 不向外暴露token信息
        if self.expires_in is not None:
            result["expires_in"] = self.expires_in
        return result

    @classmethod
    def create_success(cls, message: str = "登录成功", token: str = None,
                       expires_in: int = 3600) -> 'UserLoginResponse':
        """创建成功响应"""
        return cls(
            success=True,
            message=message,
            token=token,
            expires_in=expires_in
        )

    @classmethod
    def create_failure(cls, message: str = "登录失败", error_code: str = None) -> 'UserLoginResponse':
        """创建失败响应"""
        return cls(
            success=False,
            message=message,
            error_code=error_code
        )
