"""SSL管理SDK异常类"""


class SSLManageException(Exception):
    """SSL管理SDK基础异常类"""
    pass


class SSLManageError(SSLManageException):
    """SSL管理SDK基础异常类（向后兼容）"""
    pass


class AuthenticationError(SSLManageException):
    """认证错误（AccessKey 无效、签名错误或已过期）"""
    pass


class PermissionError(SSLManageException):
    """权限错误（AccessKey 未被授权访问该资源）"""
    pass


class ValidationError(SSLManageException):
    """参数验证错误"""
    pass


class NetworkError(SSLManageException):
    """网络错误"""
    pass


class APIError(SSLManageException):
    """API业务错误，携带状态码与业务错误码"""

    def __init__(self, message, status_code=None, err_code=None, trace_id=None):
        super().__init__(message)
        self.status_code = status_code
        self.err_code = err_code
        self.err_msg = message
        self.trace_id = trace_id

    def __str__(self):
        parts = [self.err_msg or "API调用失败"]
        if self.status_code is not None:
            parts.append(f"status={self.status_code}")
        if self.err_code is not None:
            parts.append(f"errCode={self.err_code}")
        if self.trace_id:
            parts.append(f"traceId={self.trace_id}")
        return " (".join([parts[0], ", ".join(parts[1:]) + ")"]) if len(parts) > 1 else parts[0]
