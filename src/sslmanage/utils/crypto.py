"""
加密服务模块

提供安全的数据加密和解密功能。
支持多种加密方式，包括AES加密和简单编码。
"""

import os
import base64
import hashlib
import logging
from typing import Optional

# 尝试导入cryptography库
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives import padding
    HAS_CRYPTOGRAPHY = True
except ImportError:
    HAS_CRYPTOGRAPHY = False


class CryptoService:
    """
    加密服务类
    
    提供数据加密/解密功能。如果cryptography库可用，使用AES加密；
    否则使用简单的base64编码（仅用于开发测试）。
    """
    
    def __init__(self, key: Optional[bytes] = None, iv: Optional[bytes] = None):
        """
        初始化加密服务
        
        Args:
            key: 加密密钥，如果未提供则使用默认密钥
            iv: 初始化向量，如果未提供则使用默认IV
        """
        self.logger = logging.getLogger(__name__)
        self._use_aes = HAS_CRYPTOGRAPHY
        
        if self._use_aes:
            self._init_aes_crypto(key, iv)
        else:
            self.logger.warning("cryptography库不可用，使用简单编码（不推荐用于生产环境）")
            self._init_simple_crypto()
    
    def _init_aes_crypto(self, key: Optional[bytes], iv: Optional[bytes]) -> None:
        """初始化AES加密"""
        # 使用环境变量或默认值
        if key is None:
            key_str = os.getenv('CRYPTO_KEY', '1234567890123456')
            self.key = key_str.encode('utf-8')[:32].ljust(32, b'0')  # 确保32字节
        else:
            self.key = key
            
        if iv is None:
            iv_str = os.getenv('CRYPTO_IV', '1234567890123456')
            self.iv = iv_str.encode('utf-8')[:16].ljust(16, b'0')  # 确保16字节
        else:
            self.iv = iv
            
        self._validate_aes_parameters()
    
    def _init_simple_crypto(self) -> None:
        """初始化简单加密"""
        self.salt = os.getenv('CRYPTO_SALT', 'default_salt_value')
    
    def _validate_aes_parameters(self) -> None:
        """验证AES加密参数"""
        if len(self.key) not in [16, 24, 32]:
            raise ValueError("AES密钥必须是16、24或32字节长")
        if len(self.iv) != 16:
            raise ValueError("AES IV必须是16字节长")
    
    def encrypt(self, plaintext: str) -> str:
        """
        加密明文
        
        Args:
            plaintext: 要加密的明文字符串
            
        Returns:
            str: 加密后的编码字符串
            
        Raises:
            ValueError: 输入参数无效时
            Exception: 加密过程中出现错误时
        """
        if not isinstance(plaintext, str):
            raise ValueError("明文必须是字符串类型")
        
        if self._use_aes:
            return self._aes_encrypt(plaintext)
        else:
            return self._simple_encrypt(plaintext)
    
    def decrypt(self, ciphertext: str) -> str:
        """
        解密密文
        
        Args:
            ciphertext: 要解密的编码字符串
            
        Returns:
            str: 解密后的明文字符串
            
        Raises:
            ValueError: 输入参数无效时
            Exception: 解密过程中出现错误时
        """
        if not isinstance(ciphertext, str):
            raise ValueError("密文必须是字符串类型")
        
        if self._use_aes:
            return self._aes_decrypt(ciphertext)
        else:
            return self._simple_decrypt(ciphertext)
    
    def _aes_encrypt(self, plaintext: str) -> str:
        """AES加密实现"""
        try:
            # 使用PKCS7填充
            padder = padding.PKCS7(algorithms.AES.block_size).padder()
            padded_data = padder.update(plaintext.encode('utf-8'))
            padded_data += padder.finalize()
            
            # 创建加密器
            cipher = Cipher(
                algorithms.AES(self.key),
                modes.CBC(self.iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            
            # 执行加密
            ciphertext = encryptor.update(padded_data) + encryptor.finalize()
            
            # 返回Base64编码的结果
            return base64.b64encode(ciphertext).decode('utf-8')
            
        except Exception as e:
            self.logger.error(f"AES加密失败: {str(e)}")
            raise Exception(f"AES加密失败: {str(e)}") from e
    
    def _aes_decrypt(self, ciphertext: str) -> str:
        """AES解密实现"""
        try:
            # Base64解码
            ciphertext_bytes = base64.b64decode(ciphertext)
            
            # 创建解密器
            cipher = Cipher(
                algorithms.AES(self.key),
                modes.CBC(self.iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            
            # 执行解密
            padded_plaintext = decryptor.update(ciphertext_bytes) + decryptor.finalize()
            
            # 移除填充
            unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
            plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
            
            return plaintext.decode('utf-8')
            
        except Exception as e:
            self.logger.error(f"AES解密失败: {str(e)}")
            raise Exception(f"AES解密失败: {str(e)}") from e
    
    def _simple_encrypt(self, plaintext: str) -> str:
        """简单加密实现（仅用于开发测试）"""
        try:
            # 添加盐值
            salted_text = f"{plaintext}{self.salt}"
            
            # SHA256哈希
            hash_value = hashlib.sha256(salted_text.encode('utf-8')).hexdigest()
            
            # 组合原文和哈希（用于验证）
            combined = f"{plaintext}:{hash_value[:16]}"
            
            # Base64编码
            return base64.b64encode(combined.encode('utf-8')).decode('utf-8')
            
        except Exception as e:
            self.logger.error(f"简单加密失败: {str(e)}")
            raise Exception(f"简单加密失败: {str(e)}") from e
    
    def _simple_decrypt(self, ciphertext: str) -> str:
        """简单解密实现（仅用于开发测试）"""
        try:
            # Base64解码
            decoded = base64.b64decode(ciphertext).decode('utf-8')
            
            # 分离原文和哈希
            if ':' not in decoded:
                raise ValueError("无效的加密格式")
            
            plaintext, stored_hash = decoded.rsplit(':', 1)
            
            # 验证哈希
            salted_text = f"{plaintext}{self.salt}"
            expected_hash = hashlib.sha256(salted_text.encode('utf-8')).hexdigest()[:16]
            
            if stored_hash != expected_hash:
                raise ValueError("数据完整性验证失败")
            
            return plaintext
            
        except Exception as e:
            self.logger.error(f"简单解密失败: {str(e)}")
            raise Exception(f"简单解密失败: {str(e)}") from e
    
    @property
    def encryption_method(self) -> str:
        """返回当前使用的加密方法"""
        return "AES-256-CBC" if self._use_aes else "Simple-Base64"


# 默认加密服务实例
_default_crypto_service: Optional[CryptoService] = None


def get_default_crypto_service() -> CryptoService:
    """获取默认加密服务实例"""
    global _default_crypto_service
    if _default_crypto_service is None:
        _default_crypto_service = CryptoService()
    return _default_crypto_service


def encrypt(plaintext: str) -> str:
    """便捷加密函数"""
    return get_default_crypto_service().encrypt(plaintext)


def decrypt(ciphertext: str) -> str:
    """便捷解密函数"""
    return get_default_crypto_service().decrypt(ciphertext)
