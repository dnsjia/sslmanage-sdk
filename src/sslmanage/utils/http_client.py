"""
HTTP客户端工具

提供统一的HTTP请求处理功能。
支持requests库和标准库urllib作为后端。
"""

import time
import logging
import json
from typing import Optional, Dict, Any, Union
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# 尝试导入requests库
try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from ..exceptions import NetworkError, ConfigurationError


class HTTPResponse:
    """HTTP响应封装类，统一requests和urllib的响应接口"""
    
    def __init__(self, status_code: int, headers: Dict[str, str], content: bytes, url: str):
        self.status_code = status_code
        self.headers = headers
        self.content = content
        self.url = url
        self._json_data = None
    
    def json(self) -> Dict[str, Any]:
        """解析JSON响应"""
        if self._json_data is None:
            try:
                self._json_data = json.loads(self.content.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                raise ValueError(f"响应不是有效的JSON: {e}")
        return self._json_data
    
    @property
    def text(self) -> str:
        """获取文本内容"""
        return self.content.decode('utf-8')
    
    def raise_for_status(self) -> None:
        """检查HTTP状态码，如果是错误状态则抛出异常"""
        if 400 <= self.status_code < 600:
            raise NetworkError(
                f"HTTP {self.status_code} 错误",
                status_code=self.status_code
            )


class HTTPClient:
    """
    HTTP客户端封装类

    提供统一的HTTP请求处理，支持：
    - requests库（推荐）
    - 标准库urllib（fallback）
    - 自动重试机制
    - 请求超时控制
    - 统一错误处理
    """

    def __init__(
            self,
            timeout: int = 10,
            max_retries: int = 3,
            session: Optional[Any] = None,
            logger: Optional[logging.Logger] = None
    ):
        """
        初始化HTTP客户端

        Args:
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            session: 可选的requests.Session实例
            logger: 日志记录器
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.logger = logger or logging.getLogger(__name__)
        self._use_requests = HAS_REQUESTS
        
        if self._use_requests:
            self._init_requests_client(session)
        else:
            self.logger.warning("requests库不可用，使用urllib（功能受限）")
            self._init_urllib_client()

    def _init_requests_client(self, session: Optional[Any]) -> None:
        """初始化requests客户端"""
        self.session = session or requests.Session()
        self._setup_retry_strategy()

    def _init_urllib_client(self) -> None:
        """初始化urllib客户端"""
        self.session = None

    def _setup_retry_strategy(self) -> None:
        """设置请求重试策略（仅requests）"""
        if self._use_requests and self.max_retries > 0:
            retry_strategy = Retry(
                total=self.max_retries,
                backoff_factor=0.5,
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["HEAD", "GET", "POST", "PUT", "DELETE", "OPTIONS", "TRACE"]
            )
            adapter = HTTPAdapter(max_retries=retry_strategy)
            self.session.mount("https://", adapter)
            self.session.mount("http://", adapter)

    def request(
            self,
            method: str,
            url: str,
            headers: Optional[Dict[str, str]] = None,
            **kwargs
    ) -> HTTPResponse:
        """
        发送HTTP请求

        Args:
            method: HTTP方法
            url: 请求URL
            headers: 请求头
            **kwargs: 其他请求参数

        Returns:
            HTTPResponse: 统一的响应对象

        Raises:
            NetworkError: 网络请求失败时
        """
        if self._use_requests:
            return self._requests_request(method, url, headers, **kwargs)
        else:
            return self._urllib_request(method, url, headers, **kwargs)

    def _requests_request(
            self,
            method: str,
            url: str,
            headers: Optional[Dict[str, str]],
            **kwargs
    ) -> HTTPResponse:
        """使用requests发送请求"""
        try:
            self.logger.debug(f"发送{method}请求到: {url}")

            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                timeout=self.timeout,
                **kwargs
            )

            self.logger.debug(f"收到响应: {response.status_code}")

            # 转换为统一响应格式
            return HTTPResponse(
                status_code=response.status_code,
                headers=dict(response.headers),
                content=response.content,
                url=response.url
            )

        except requests.exceptions.Timeout as e:
            error_msg = f"请求超时: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="TIMEOUT") from e

        except requests.exceptions.ConnectionError as e:
            error_msg = f"连接错误: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="CONNECTION_ERROR") from e

        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP错误: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="HTTP_ERROR") from e

        except requests.exceptions.RequestException as e:
            error_msg = f"请求异常: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="REQUEST_ERROR") from e

    def _urllib_request(
            self,
            method: str,
            url: str,
            headers: Optional[Dict[str, str]],
            **kwargs
    ) -> HTTPResponse:
        """使用urllib发送请求"""
        try:
            self.logger.debug(f"发送{method}请求到: {url}")

            # 处理请求数据
            data = None
            if 'json' in kwargs:
                data = json.dumps(kwargs['json']).encode('utf-8')
                headers = headers or {}
                headers['Content-Type'] = 'application/json'
            elif 'data' in kwargs:
                data = kwargs['data']
                if isinstance(data, dict):
                    data = urlencode(data).encode('utf-8')
                elif isinstance(data, str):
                    data = data.encode('utf-8')

            # 创建请求
            req = Request(url, data=data, headers=headers or {})
            req.get_method = lambda: method.upper()

            # 发送请求
            with urlopen(req, timeout=self.timeout) as response:
                status_code = response.getcode()
                response_headers = dict(response.headers)
                content = response.read()

                self.logger.debug(f"收到响应: {status_code}")

                return HTTPResponse(
                    status_code=status_code,
                    headers=response_headers,
                    content=content,
                    url=response.geturl()
                )

        except HTTPError as e:
            error_msg = f"HTTP错误 {e.code}: {e.reason}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, status_code=e.code, error_code="HTTP_ERROR") from e

        except URLError as e:
            error_msg = f"URL错误: {str(e.reason)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="URL_ERROR") from e

        except Exception as e:
            error_msg = f"请求异常: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="REQUEST_ERROR") from e

    def get(self, url: str, **kwargs) -> HTTPResponse:
        """发送GET请求"""
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> HTTPResponse:
        """发送POST请求"""
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs) -> HTTPResponse:
        """发送PUT请求"""
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs) -> HTTPResponse:
        """发送DELETE请求"""
        return self.request("DELETE", url, **kwargs)

    def close(self) -> None:
        """关闭HTTP会话"""
        if self._use_requests and self.session:
            self.session.close()

    @property
    def backend(self) -> str:
        """返回当前使用的HTTP后端"""
        return "requests" if self._use_requests else "urllib"
