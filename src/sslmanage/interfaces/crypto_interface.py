"""
加密服务接口定义

定义加密相关的接口抽象，支持不同的加密算法实现。
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class ICryptoService(ABC):
    """加密服务接口"""
    
    @abstractmethod
    def encrypt(self, data: str, key: Optional[str] = None) -> str:
        """
        加密数据
        
        Args:
            data: 待加密数据
            key: 加密密钥（可选）
            
        Returns:
            str: 加密后的数据
        """
        pass
    
    @abstractmethod
    def decrypt(self, encrypted_data: str, key: Optional[str] = None) -> str:
        """
        解密数据
        
        Args:
            encrypted_data: 加密数据
            key: 解密密钥（可选）
            
        Returns:
            str: 解密后的数据
        """
        pass
    
    @abstractmethod
    def hash(self, data: str, algorithm: str = "sha256") -> str:
        """
        计算哈希值
        
        Args:
            data: 待计算数据
            algorithm: 哈希算法
            
        Returns:
            str: 哈希值
        """
        pass
    
    @abstractmethod
    def generate_key(self, length: int = 32) -> str:
        """
        生成随机密钥
        
        Args:
            length: 密钥长度
            
        Returns:
            str: 随机密钥
        """
        pass
    
    @abstractmethod
    def verify_signature(self, data: str, signature: str, public_key: str) -> bool:
        """
        验证数字签名
        
        Args:
            data: 原始数据
            signature: 数字签名
            public_key: 公钥
            
        Returns:
            bool: 验证结果
        """
        pass