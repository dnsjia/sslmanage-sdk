"""
验证器模块

提供各种输入验证功能。
"""

import re
from typing import Dict
from urllib.parse import urlparse


class URLValidator:
    """URL验证器"""

    @staticmethod
    def validate_url(url: str, require_https: bool = True) -> bool:
        """
        验证URL格式

        Args:
            url: 待验证的URL
            require_https: 是否要求HTTPS协议

        Returns:
            bool: 验证结果
        """
        try:
            result = urlparse(url)

            # 检查基本格式
            if not all([result.scheme, result.netloc]):
                return False

            # 检查协议
            if require_https and result.scheme != 'https':
                return False

            return True
        except Exception:
            return False

    @staticmethod
    def validate_domain(domain: str) -> bool:
        """验证域名格式"""
        pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
        return re.match(pattern, domain) is not None


class InputValidator:
    """输入验证器"""

    @staticmethod
    def validate_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """验证手机号格式（中国大陆）"""
        pattern = r'^1[3-9]\d{9}$'
        return re.match(pattern, phone) is not None

    @staticmethod
    def sanitize_string(text: str, max_length: int = 255) -> str:
        """
        清理和验证字符串输入

        Args:
            text: 待清理的字符串
            max_length: 最大长度限制

        Returns:
            str: 清理后的字符串
        """
        if not isinstance(text, str):
            return ""

        # 移除首尾空白字符
        cleaned = text.strip()

        # 长度限制
        if len(cleaned) > max_length:
            cleaned = cleaned[:max_length]

        return cleaned

    @staticmethod
    def validate_username(username: str) -> bool:
        """验证用户名格式（字母、数字、下划线，3-20位）"""
        pattern = r'^[a-zA-Z0-9_]{3,20}$'
        return re.match(pattern, username) is not None

    @staticmethod
    def validate_password_strength(password: str) -> Dict[str, bool]:
        """
        验证密码强度

        Returns:
            Dict[str, bool]: 包含各项强度检查结果
        """
        return {
            "length": len(password) >= 8,
            "has_upper": bool(re.search(r'[A-Z]', password)),
            "has_lower": bool(re.search(r'[a-z]', password)),
            "has_digit": bool(re.search(r'\d', password)),
            "has_special": bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
        }

    @staticmethod
    def validate_domain(domain: str) -> bool:
        """验证域名格式"""
        return URLValidator.validate_domain(domain)
