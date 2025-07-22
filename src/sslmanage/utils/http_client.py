"""
HTTP客户端工具

提供统一的HTTP请求处理功能。
"""

import time
import logging
from typing import Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.sslmanage.exceptions import NetworkError, ConfigurationError


class HTTPClient:
    """
    HTTP客户端封装类

    提供统一的HTTP请求处理，包括：
    - 自动重试机制
    - 请求超时控制
    - 统一错误处理
    - 请求日志记录
    """

    def __init__(
            self,
            timeout: int = 10,
            max_retries: int = 3,
            session: Optional[requests.Session] = None,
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
        self.session = session or requests.Session()

        self._setup_retry_strategy()

    def _setup_retry_strategy(self) -> None:
        """设置请求重试策略"""
        if self.max_retries > 0:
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
    ) -> requests.Response:
        """
        发送HTTP请求

        Args:
            method: HTTP方法
            url: 请求URL
            headers: 请求头
            **kwargs: 其他请求参数

        Returns:
            requests.Response: 响应对象

        Raises:
            NetworkError: 网络请求失败时
        """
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
            response.raise_for_status()

            return response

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
            raise NetworkError(error_msg, status_code=response.status_code, error_code="HTTP_ERROR") from e

        except requests.exceptions.RequestException as e:
            error_msg = f"请求异常: {str(e)}"
            self.logger.error(error_msg)
            raise NetworkError(error_msg, error_code="REQUEST_ERROR") from e

    def get(self, url: str, **kwargs) -> requests.Response:
        """发送GET请求"""
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> requests.Response:
        """发送POST请求"""
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs) -> requests.Response:
        """发送PUT请求"""
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs) -> requests.Response:
        """发送DELETE请求"""
        return self.request("DELETE", url, **kwargs)

    def close(self) -> None:
        """关闭HTTP会话"""
        if self.session:
            self.session.close()
