"""
加密服务模块

提供密码加密、解密和相关安全功能。
"""

import hashlib
import base64
import secrets
from typing import Optional


class CryptoService:
    """
    加密服务类，提供密码加密和安全相关功能

    支持多种加密算法和安全特性：
    - SHA256密码加密
    - 随机盐值生成
    - Base64编码
    """

    def __init__(self, salt: Optional[str] = None, algorithm: str = "sha256"):
        """
        初始化加密服务

        Args:
            salt: 加密盐值，如果不提供则自动生成
            algorithm: 加密算法，默认为sha256
        """
        self.salt = salt or self._generate_salt()
        self.algorithm = algorithm.lower()

        if self.algorithm not in ["sha256", "sha512", "md5"]:
            raise ValueError(f"不支持的加密算法: {algorithm}")

    def _generate_salt(self, length: int = 32) -> str:
        """生成随机盐值"""
        return secrets.token_hex(length)

    def encrypt(self, password: str) -> str:
        """
        加密密码

        Args:
            password: 原始密码

        Returns:
            str: 加密后的密码

        Raises:
            ValueError: 当密码为空时
        """
        if not password:
            raise ValueError("密码不能为空")

        # 添加盐值
        salted_password = f"{password}{self.salt}"

        # 根据算法选择加密方式
        if self.algorithm == "sha256":
            encrypted = hashlib.sha256(salted_password.encode()).hexdigest()
        elif self.algorithm == "sha512":
            encrypted = hashlib.sha512(salted_password.encode()).hexdigest()
        elif self.algorithm == "md5":
            encrypted = hashlib.md5(salted_password.encode()).hexdigest()
        else:
            raise ValueError(f"不支持的加密算法: {self.algorithm}")

        # Base64编码
        return base64.b64encode(encrypted.encode()).decode()

    def verify(self, password: str, encrypted_password: str) -> bool:
        """
        验证密码

        Args:
            password: 原始密码
            encrypted_password: 加密后的密码

        Returns:
            bool: 验证结果
        """
        try:
            return self.encrypt(password) == encrypted_password
        except Exception:
            return False

    def generate_token(self, length: int = 32) -> str:
        """生成随机令牌"""
        return secrets.token_urlsafe(length)
