"""
测试加密服务模块
"""

import unittest
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sslmanage.crypto import CryptoService, encrypt, decrypt


class TestCryptoService(unittest.TestCase):
    """测试CryptoService类"""
    
    def setUp(self):
        """设置测试环境"""
        self.crypto_service = CryptoService()
    
    def test_encrypt_decrypt_basic(self):
        """测试基本的加密解密功能"""
        original_text = "Hello, World!"
        
        # 加密
        encrypted = self.crypto_service.encrypt(original_text)
        self.assertIsInstance(encrypted, str)
        self.assertNotEqual(encrypted, original_text)
        
        # 解密
        decrypted = self.crypto_service.decrypt(encrypted)
        self.assertEqual(decrypted, original_text)
    
    def test_encrypt_decrypt_chinese(self):
        """测试中文字符的加密解密"""
        original_text = "你好，世界！这是一个测试。"
        
        # 加密
        encrypted = self.crypto_service.encrypt(original_text)
        self.assertIsInstance(encrypted, str)
        
        # 解密
        decrypted = self.crypto_service.decrypt(encrypted)
        self.assertEqual(decrypted, original_text)
    
    def test_encrypt_decrypt_empty_string(self):
        """测试空字符串的加密解密"""
        original_text = ""
        
        # 加密
        encrypted = self.crypto_service.encrypt(original_text)
        self.assertIsInstance(encrypted, str)
        
        # 解密
        decrypted = self.crypto_service.decrypt(encrypted)
        self.assertEqual(decrypted, original_text)
    
    def test_encrypt_decrypt_long_text(self):
        """测试长文本的加密解密"""
        original_text = "A" * 1000  # 1000个字符的长文本
        
        # 加密
        encrypted = self.crypto_service.encrypt(original_text)
        self.assertIsInstance(encrypted, str)
        
        # 解密
        decrypted = self.crypto_service.decrypt(encrypted)
        self.assertEqual(decrypted, original_text)
    
    def test_encrypt_invalid_input(self):
        """测试无效输入的处理"""
        with self.assertRaises(ValueError):
            self.crypto_service.encrypt(123)  # 非字符串输入
        
        with self.assertRaises(ValueError):
            self.crypto_service.encrypt(None)  # None输入
    
    def test_decrypt_invalid_input(self):
        """测试解密时无效输入的处理"""
        with self.assertRaises(ValueError):
            self.crypto_service.decrypt(123)  # 非字符串输入
        
        with self.assertRaises(ValueError):
            self.crypto_service.decrypt(None)  # None输入
    
    def test_convenience_functions(self):
        """测试便捷函数"""
        original_text = "Test convenience functions"
        
        # 使用便捷函数加密
        encrypted = encrypt(original_text)
        self.assertIsInstance(encrypted, str)
        
        # 使用便捷函数解密
        decrypted = decrypt(encrypted)
        self.assertEqual(decrypted, original_text)
    
    def test_consistent_encryption(self):
        """测试相同输入的加密结果是否一致（由于使用固定IV，结果应该一致）"""
        text = "Consistency test"
        
        encrypted1 = self.crypto_service.encrypt(text)
        encrypted2 = self.crypto_service.encrypt(text)
        
        # 由于使用固定IV，相同输入应该产生相同的加密结果
        self.assertEqual(encrypted1, encrypted2)


if __name__ == '__main__':
    unittest.main()