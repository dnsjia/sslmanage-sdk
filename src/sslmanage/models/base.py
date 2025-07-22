"""
基础数据模型

定义通用的响应结构和基础数据类型。
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class BaseResponse:
    """
    基础响应结构

    Attributes:
        success: 操作是否成功
        message: 响应消息
        data: 响应数据
        error_code: 错误代码
    """
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error_code: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {
            "success": self.success,
            "message": self.message,
        }
        if self.data is not None:
            result["data"] = self.data
        if self.error_code is not None:
            result["error_code"] = self.error_code
        return result

    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'BaseResponse':
        """从API响应创建实例"""
        return cls(
            success=data.get("errCode") == 0,
            message=data.get("errMsg", ""),
            data=data.get("data"),
            error_code=str(data.get("errCode")) if data.get("errCode") != 0 else None
        )
