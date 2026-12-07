"""
SSL管理系统 Python SDK 客户端
"""

import json
import time
import hmac
import hashlib
from typing import Dict, Any, Optional, Union
from urllib.parse import urlencode

import requests
from .exceptions import (
    SSLManageException,
    AuthenticationError,
    PermissionError as SDKPermissionError,
    APIError,
)


class Client:
    """SSL管理系统客户端"""

    def __init__(self, base_url: str, access_key_id: str, secret_key: str, timeout: int = 30):
        """
        初始化客户端

        Args:
            base_url: API基础URL
            access_key_id: AccessKey ID
            secret_key: Secret Key
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.access_key_id = access_key_id
        self.secret_key = secret_key
        self.timeout = timeout

        self._init_managers()

    def _init_managers(self):
        """初始化各功能管理器"""
        # 延迟导入避免循环依赖
        from .domain import DomainManager
        from .ssl import SSLManager
        from .agent import AgentManager
        from .contact import ContactManager
        from .deploy import DeployManager
        from .monitor import MonitorManager
        from .access_key import AccessKeyManager

        self.domain = DomainManager(self)
        self.ssl = SSLManager(self)
        self.agent = AgentManager(self)
        self.contact = ContactManager(self)
        self.deploy = DeployManager(self)
        self.monitor = MonitorManager(self)
        self.access_key = AccessKeyManager(self)

    def _generate_signature(self, method: str, uri: str, body_md5: str, timestamp: str) -> str:
        """
        生成HMAC-SHA256签名
        """
        string_to_sign = f"{method}\n{uri}\n{body_md5}\n{timestamp}"
        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _calculate_md5(self, data: Union[str, bytes]) -> str:
        """计算MD5值"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.md5(data).hexdigest()

    @staticmethod
    def _normalize_params(params: Dict[str, Any]) -> Dict[str, Any]:
        normalized = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, bool):
                normalized[key] = 'true' if value else 'false'
            else:
                normalized[key] = value
        return normalized

    def _build_uri_with_params(self, path: str, params: Optional[Dict[str, Any]] = None) -> str:
        """
        构建包含查询参数的URI

        参数按 key 排序后再编码，与服务端 url.Query().Encode() 的签名口径保持一致。
        """
        if params:
            normalized = self._normalize_params(params)
            if normalized:
                query_string = urlencode(sorted(normalized.items()))
                return f"{path}?{query_string}"
        return path

    def _prepare_request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None,
                        data: Optional[Dict[str, Any]] = None) -> tuple:
        """
        准备请求参数

        Returns:
            (完整URL, 请求头, 请求体)
        """
        uri = self._build_uri_with_params(path, params)
        url = f"{self.base_url}{uri}"

        body = ""
        if data is not None:
            body = json.dumps(data, separators=(',', ':'))

        body_md5 = self._calculate_md5(body) if body else ""
        timestamp = str(int(time.time()))
        signature = self._generate_signature(method, uri, body_md5, timestamp)

        headers = {
            'Content-Type': 'application/json',
            'X-Access-Key-Id': self.access_key_id,
            'X-Timestamp': timestamp,
            'X-Signature': signature,
            'User-Agent': 'SSLManage-Python-SDK/1.1.0'
        }

        return url, headers, body

    def _make_raw_request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None,
                         data: Optional[Dict[str, Any]] = None) -> requests.Response:
        """发送原始HTTP请求"""
        url, headers, body = self._prepare_request(method, path, params, data)

        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                data=body if body else None,
                timeout=self.timeout
            )
            return response
        except requests.exceptions.RequestException as e:
            raise SSLManageException(f"请求失败: {str(e)}")

    @staticmethod
    def _raise_for_response(response: requests.Response) -> None:
        """将 HTTP 错误状态转换为对应异常"""
        if response.status_code < 400:
            return

        message = ''
        err_code = None
        trace_id = None
        try:
            payload = response.json()
            message = payload.get('message') or payload.get('errMsg') or payload.get('msg') or ''
            err_code = payload.get('errCode') or payload.get('code')
            trace_id = payload.get('traceId')
        except ValueError:
            message = (response.text or '').strip()[:256]

        if response.status_code == 401:
            raise AuthenticationError(message or '认证失败：AccessKey 无效或签名错误')
        if response.status_code == 403:
            raise SDKPermissionError(message or '权限不足：当前 AccessKey 未被授权')
        raise APIError(message or f'请求失败，状态码: {response.status_code}',
                       status_code=response.status_code, err_code=err_code, trace_id=trace_id)

    def make_request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None,
                    data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        发送HTTP请求并解析JSON响应

        Raises:
            AuthenticationError: 认证失败
            PermissionError: 权限不足
            APIError: 其他HTTP错误
            SSLManageException: 响应解析失败
        """
        response = self._make_raw_request(method, path, params, data)
        self._raise_for_response(response)

        try:
            return response.json()
        except ValueError:
            raise SSLManageException(f"响应解析失败，状态码: {response.status_code}")

    @staticmethod
    def ensure_ok(result: Dict[str, Any], action: str = 'API调用') -> Dict[str, Any]:
        """校验业务错误码，非 0 时抛出 APIError"""
        err_code = result.get('errCode', 0)
        if err_code != 0:
            raise APIError(
                result.get('errMsg') or result.get('msg') or f'{action}失败',
                err_code=err_code,
                trace_id=result.get('traceId'),
            )
        return result

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """GET请求"""
        return self.make_request('GET', path, params=params)

    def post(self, path: str, data: Optional[Dict[str, Any]] = None,
             params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """POST请求（可按需附带查询参数）"""
        return self.make_request('POST', path, params=params, data=data)

    def put(self, path: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """PUT请求"""
        return self.make_request('PUT', path, data=data)

    def delete(self, path: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """DELETE请求"""
        return self.make_request('DELETE', path, data=data)

    def download(self, url: str) -> bytes:
        """下载已签名的文件地址（如证书包 OSS 链接）"""
        try:
            response = requests.get(url, timeout=self.timeout)
        except requests.exceptions.RequestException as e:
            raise SSLManageException(f"下载失败: {str(e)}")
        if response.status_code != 200:
            raise SSLManageException(f"下载失败，状态码: {response.status_code}")
        return response.content

    def test_connection(self) -> bool:
        """
        测试连接

        Returns:
            连接是否成功
        """
        try:
            self.ssl.list_certificates(page=1, page_size=1)
            return True
        except Exception:
            return False
