"""
基础数据模型

定义通用的响应结构和基础数据类型。
"""

from typing import Dict, Any, Optional, Union
from dataclasses import dataclass
import json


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


@dataclass
class HTTPResponse:
    """
    HTTP响应封装

    Attributes:
        status_code: HTTP状态码
        headers: 响应头
        content: 响应内容（字节）
        text: 响应文本
        encoding: 编码
        url: 请求URL
    """
    status_code: int
    headers: Dict[str, str]
    content: bytes
    text: str
    encoding: Optional[str] = None
    url: Optional[str] = None

    def json(self) -> Dict[str, Any]:
        """解析JSON响应"""
        try:
            return json.loads(self.text)
        except (json.JSONDecodeError, ValueError) as e:
            raise ValueError(f"无法解析JSON响应: {e}")

    def is_success(self) -> bool:
        """检查是否为成功响应"""
        return 200 <= self.status_code < 300

    def raise_for_status(self) -> None:
        """检查HTTP状态，如有错误则抛出异常"""
        if not self.is_success():
            raise Exception(f"HTTP {self.status_code}: {self.text}")


@dataclass 
class PaginatedResponse:
    """
    分页响应结构

    Attributes:
        data: 数据列表
        total: 总数量
        page: 当前页码
        page_size: 每页大小
        has_next: 是否有下一页
        has_prev: 是否有上一页
    """
    data: list
    total: int
    page: int
    page_size: int
    has_next: bool = False
    has_prev: bool = False

    @property
    def total_pages(self) -> int:
        """总页数"""
        return (self.total + self.page_size - 1) // self.page_size
