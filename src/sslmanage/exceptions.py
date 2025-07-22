"""
自定义异常模块

定义了SDK中使用的所有异常类，提供清晰的错误分类和处理机制。
"""


class SDKException(Exception):
    """SDK基础异常类"""

    def __init__(self, message: str, error_code: str = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code

    def __str__(self):
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message


class AuthenticationError(SDKException):
    """认证相关异常 - 当用户认证失败或Token无效时抛出"""
    pass


class NetworkError(SDKException):
    """网络请求相关异常 - 当网络连接或HTTP请求失败时抛出"""

    def __init__(self, message: str, status_code: int = None, error_code: str = None):
        super().__init__(message, error_code)
        self.status_code = status_code


class APIException(SDKException):
    """API调用相关异常 - 当API返回错误响应时抛出"""

    def __init__(self, message: str, api_code: int = None, error_code: str = None):
        super().__init__(message, error_code)
        self.api_code = api_code


class ValidationError(SDKException):
    """参数验证相关异常 - 当输入参数不符合要求时抛出"""
    pass


class ConfigurationError(SDKException):
    """配置相关异常 - 当SDK配置不正确时抛出"""
    pass


class CryptoError(SDKException):
    """加密相关异常 - 当加密解密操作失败时抛出"""
    pass
