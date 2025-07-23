"""
API端点包

包含所有API端点的实现。
"""

from .base import BaseAPI, PaginatedAPI
from .endpoints.auth import AuthAPI
from .endpoints.user import UserAPI

__all__ = [
    'BaseAPI',
    'PaginatedAPI',
    'AuthAPI',
    'UserAPI'
]
