"""
加密服务实现

提供各种加密算法的具体实现。
"""

import hashlib
import hmac
import secrets
import base64
from typing import Optional, Dict
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization

from ..interfaces import ICryptoService
from ..exceptions import CryptoError


class CryptoService(ICryptoService):
    """加密服务实现类"""
    
    def __init__(self, default_key: Optional[str] = None):
        """
        初始化加密服务
        
        Args:
            default_key: 默认加密密钥
        """
        self._default_key = default_key
        self._fernet_cache: Dict[str, Fernet] = {}
    
    def encrypt(self, data: str, key: Optional[str] = None) -> str:
        """
        加密数据（使用对称加密）
        
        Args:
            data: 待加密数据
            key: 加密密钥
            
        Returns:
            str: 加密后的数据（Base64编码）
        """
        try:
            encryption_key = key or self._default_key
            if not encryption_key:
                encryption_key = self.generate_key(32)
            
            fernet = self._get_fernet(encryption_key)
            encrypted_data = fernet.encrypt(data.encode('utf-8'))
            
            return base64.b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            raise CryptoError(f"加密失败: {e}")
    
    def decrypt(self, encrypted_data: str, key: Optional[str] = None) -> str:
        """
        解密数据
        
        Args:
            encrypted_data: 加密数据（Base64编码）
            key: 解密密钥
            
        Returns:
            str: 解密后的数据
        """
        try:
            decryption_key = key or self._default_key
            if not decryption_key:
                raise CryptoError("缺少解密密钥")
            
            fernet = self._get_fernet(decryption_key)
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            decrypted_data = fernet.decrypt(encrypted_bytes)
            
            return decrypted_data.decode('utf-8')
        except Exception as e:
            raise CryptoError(f"解密失败: {e}")
    
    def hash(self, data: str, algorithm: str = "sha256") -> str:
        """
        计算哈希值
        
        Args:
            data: 待计算数据
            algorithm: 哈希算法
            
        Returns:
            str: 哈希值（十六进制）
        """
        try:
            data_bytes = data.encode('utf-8')
            
            if algorithm.lower() == "md5":
                hash_obj = hashlib.md5(data_bytes)
            elif algorithm.lower() == "sha1":
                hash_obj = hashlib.sha1(data_bytes)
            elif algorithm.lower() == "sha256":
                hash_obj = hashlib.sha256(data_bytes)
            elif algorithm.lower() == "sha512":
                hash_obj = hashlib.sha512(data_bytes)
            else:
                raise CryptoError(f"不支持的哈希算法: {algorithm}")
            
            return hash_obj.hexdigest()
        except Exception as e:
            raise CryptoError(f"哈希计算失败: {e}")
    
    def generate_key(self, length: int = 32) -> str:
        """
        生成随机密钥
        
        Args:
            length: 密钥长度（字节）
            
        Returns:
            str: 随机密钥（Base64编码）
        """
        try:
            random_bytes = secrets.token_bytes(length)
            return base64.b64encode(random_bytes).decode('utf-8')
        except Exception as e:
            raise CryptoError(f"密钥生成失败: {e}")
    
    def verify_signature(self, data: str, signature: str, public_key: str) -> bool:
        """
        验证数字签名
        
        Args:
            data: 原始数据
            signature: 数字签名（Base64编码）
            public_key: 公钥（PEM格式）
            
        Returns:
            bool: 验证结果
        """
        try:
            # 加载公钥
            public_key_obj = serialization.load_pem_public_key(
                public_key.encode('utf-8')
            )
            
            # 解码签名
            signature_bytes = base64.b64decode(signature.encode('utf-8'))
            
            # 验证签名
            public_key_obj.verify(
                signature_bytes,
                data.encode('utf-8'),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return True
        except Exception:
            return False
    
    def hmac_sign(self, data: str, secret_key: str, algorithm: str = "sha256") -> str:
        """
        HMAC签名
        
        Args:
            data: 待签名数据
            secret_key: 密钥
            algorithm: 哈希算法
            
        Returns:
            str: HMAC签名（十六进制）
        """
        try:
            key_bytes = secret_key.encode('utf-8')
            data_bytes = data.encode('utf-8')
            
            if algorithm.lower() == "sha256":
                hash_func = hashlib.sha256
            elif algorithm.lower() == "sha512":
                hash_func = hashlib.sha512
            elif algorithm.lower() == "md5":
                hash_func = hashlib.md5
            else:
                raise CryptoError(f"不支持的HMAC算法: {algorithm}")
            
            signature = hmac.new(key_bytes, data_bytes, hash_func)
            return signature.hexdigest()
        except Exception as e:
            raise CryptoError(f"HMAC签名失败: {e}")
    
    def _get_fernet(self, key: str) -> Fernet:
        """获取Fernet实例（带缓存）"""
        if key not in self._fernet_cache:
            # 从密钥派生Fernet密钥
            fernet_key = self._derive_fernet_key(key)
            self._fernet_cache[key] = Fernet(fernet_key)
        
        return self._fernet_cache[key]
    
    def _derive_fernet_key(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """从密码派生Fernet密钥"""
        if salt is None:
            salt = b"sslmanage_salt"  # 固定盐值，实际使用中应该随机生成
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
        return key