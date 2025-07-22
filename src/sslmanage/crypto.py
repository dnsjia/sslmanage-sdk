"""
加密服务模块 - CryptoJS风格的AES加密实现

提供与CryptoJS兼容的AES加密和解密功能。
使用固定的密钥和IV，采用CBC模式和PKCS7填充。
"""

import base64
from Cryptodome.Cipher import AES
from Cryptodome.Util.Padding import pad, unpad


class CryptoService:
    """
    CryptoJS风格的AES加密服务
    
    使用固定的密钥和IV进行AES-256-CBC加密，兼容CryptoJS的默认配置。
    """
    
    def __init__(self):
        # 固定密钥和IV，与CryptoJS示例保持一致
        self.key = '1234567890123456'.encode('utf-8')
        self.iv = '1234567890123456'.encode('utf-8')
    
    def encrypt(self, word):
        """
        加密明文字符串
        
        Args:
            word (str): 要加密的明文字符串
            
        Returns:
            str: 加密后的Base64编码字符串
        """
        if not isinstance(word, str):
            raise ValueError("输入必须是字符串类型")
        
        # 将字符串转换为字节
        plaintext = word.encode('utf-8')
        
        # 创建AES加密器
        cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
        
        # 使用PKCS7填充
        padded_data = pad(plaintext, AES.block_size)
        
        # 执行加密
        encrypted = cipher.encrypt(padded_data)
        
        # 返回Base64编码的结果
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt(self, word):
        """
        解密密文字符串
        
        Args:
            word (str): 要解密的Base64编码字符串
            
        Returns:
            str: 解密后的明文字符串
        """
        if not isinstance(word, str):
            raise ValueError("输入必须是字符串类型")
        
        # Base64解码
        encrypted_data = base64.b64decode(word)
        
        # 创建AES解密器
        cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
        
        # 执行解密
        decrypted_data = cipher.decrypt(encrypted_data)
        
        # 移除PKCS7填充
        plaintext = unpad(decrypted_data, AES.block_size)
        
        # 返回UTF-8字符串
        return plaintext.decode('utf-8')


# 默认加密服务实例
_default_crypto_service = None


def get_default_crypto_service():
    """获取默认加密服务实例"""
    global _default_crypto_service
    if _default_crypto_service is None:
        _default_crypto_service = CryptoService()
    return _default_crypto_service


def encrypt(plaintext):
    """便捷加密函数"""
    return get_default_crypto_service().encrypt(plaintext)


def decrypt(ciphertext):
    """便捷解密函数"""
    return get_default_crypto_service().decrypt(ciphertext)