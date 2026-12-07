#!/usr/bin/env python3
"""
测试SSL管理SDK的导入
"""

import sys
import os

# 添加SDK路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # 测试导入异常类
    from sslmanage_sdk.exceptions import (
        SSLManageException,
        SSLManageError,
        AuthenticationError
    )
    print("✓ 异常类导入成功")

    # 测试导入SSL模块
    from sslmanage_sdk.ssl import SSLManager, SSLCertificate
    print("✓ SSL模块导入成功")

    # 测试SSL证书类
    test_data = {
        'id': 123,
        'domain': 'example.com',
        'status': 'active',
        'issueDate': '2024-01-01',
        'expireDate': '2025-01-01',
        'issuer': 'Let\'s Encrypt',
        'serialNumber': 'ABC123',
        'algorithm': 'RSA-2048'
    }
    
    cert = SSLCertificate(test_data)
    print(f"✓ SSL证书对象创建成功: {cert}")

    print("\n所有基础功能测试通过！")
    print("注意：完整功能测试需要安装 requests 库")
    
except ImportError as e:
    print(f"✗ 导入失败: {e}")
except Exception as e:
    print(f"✗ 测试失败: {e}")