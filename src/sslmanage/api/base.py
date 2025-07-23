"""
API基础类

提供所有API端点的基础功能和统一接口。
"""

import logging
from typing import Optional, Dict, Any, Union, Callable
from urllib.parse import urljoin

from sslmanage.utils.http_client import HTTPClient, HTTPResponse
from sslmanage.utils.headers import HeaderManager, default_header_manager
from sslmanage.exceptions import APIException, AuthenticationError, NetworkError


class BaseAPI:
    """
    API基础类

    提供所有API端点的共同功能：
    - 统一的请求头管理
    - 错误处理和重试机制
    - URL构建
    - 响应处理
    - 日志记录
    """

    def __init__(self, 
                 http_client: HTTPClient,
                 base_url: str,
                 api_version: str = "v1",
                 header_manager: Optional[HeaderManager] = None,
                 logger: Optional[logging.Logger] = None):
        """
        初始化API基础类

        Args:
            http_client: HTTP客户端实例
            base_url: API基础URL
            api_version: API版本
            header_manager: 请求头管理器，如果为None则使用默认管理器
            logger: 日志记录器
        """
        self.http_client = http_client
        self.base_url = base_url.rstrip("/")
        self.api_version = api_version
        self.header_manager = header_manager or default_header_manager
        self.logger = logger or logging.getLogger(self.__class__.__name__)

    def _build_url(self, endpoint: str, **path_params) -> str:
        """
        构建完整的API URL

        Args:
            endpoint: API端点路径（如：/user/login）
            **path_params: 路径参数，用于路径模板替换

        Returns:
            str: 完整的API URL
        """
        # 确保endpoint以/开头
        if not endpoint.startswith("/"):
            endpoint = "/" + endpoint

        # 格式化路径参数
        if path_params:
            endpoint = endpoint.format(**path_params)

        # 构建完整URL
        api_path = f"/api/{self.api_version}{endpoint}"
        return urljoin(self.base_url + "/", api_path.lstrip("/"))

    def _prepare_headers(self, 
                        additional_headers: Optional[Dict[str, str]] = None,
                        require_auth: bool = True,
                        include_content_type: bool = True) -> Dict[str, str]:
        """
        准备请求头

        Args:
            additional_headers: 额外的请求头
            require_auth: 是否需要认证头
            include_content_type: 是否包含Content-Type头

        Returns:
            Dict[str, str]: 准备好的请求头

        Raises:
            AuthenticationError: 需要认证但Token不存在时
        """
        if require_auth and not self.header_manager.has_token():
            raise AuthenticationError("操作需要认证，请先登录")

        return self.header_manager.get_headers(
            additional_headers=additional_headers,
            include_auth=require_auth,
            include_content_type=include_content_type
        )

    def _handle_response(self, 
                        response: HTTPResponse,
                        expected_status: Union[int, list, tuple] = 200,
                        error_handler: Optional[Callable[[Dict[str, Any]], Exception]] = None) -> Dict[str, Any]:
        """
        处理API响应

        Args:
            response: HTTP响应对象
            expected_status: 期望的状态码（单个状态码或状态码列表）
            error_handler: 自定义错误处理函数

        Returns:
            Dict[str, Any]: 解析后的响应数据

        Raises:
            APIException: API返回错误时
            AuthenticationError: 认证失败时
            NetworkError: 网络错误时
        """
        # 检查HTTP状态码
        if isinstance(expected_status, int):
            expected_status = [expected_status]
        
        if response.status_code not in expected_status:
            if response.status_code == 401:
                raise AuthenticationError(f"认证失败: HTTP {response.status_code}")
            elif response.status_code == 403:
                raise AuthenticationError(f"权限不足: HTTP {response.status_code}")
            else:
                raise NetworkError(
                    f"HTTP错误: {response.status_code}",
                    status_code=response.status_code
                )

        # 解析JSON响应
        try:
            data = response.json()
        except ValueError as e:
            raise APIException(f"响应不是有效的JSON: {e}")

        # 检查API级别的错误
        if isinstance(data, dict):
            error_code = data.get("errCode")
            error_msg = data.get("errMsg", "未知错误")

            if error_code is not None and error_code != 0:
                # 使用自定义错误处理器
                if error_handler:
                    exception = error_handler(data)
                    if exception:
                        raise exception

                # 默认错误处理
                if error_code == 401:
                    raise AuthenticationError(f"认证失败: {error_msg}")
                elif error_code == 403:
                    raise AuthenticationError(f"权限不足: {error_msg}")
                else:
                    raise APIException(f"API错误 {error_code}: {error_msg}", api_code=error_code)

        return data

    def _request(self, 
                method: str,
                endpoint: str,
                require_auth: bool = True,
                expected_status: Union[int, list, tuple] = 200,
                error_handler: Optional[Callable[[Dict[str, Any]], Exception]] = None,
                headers: Optional[Dict[str, str]] = None,
                **kwargs) -> Dict[str, Any]:
        """
        发送HTTP请求的通用方法

        Args:
            method: HTTP方法
            endpoint: API端点
            require_auth: 是否需要认证
            expected_status: 期望的状态码
            error_handler: 自定义错误处理函数
            headers: 额外的请求头
            **kwargs: 其他请求参数

        Returns:
            Dict[str, Any]: API响应数据

        Raises:
            AuthenticationError: 认证相关错误
            APIException: API调用错误
            NetworkError: 网络相关错误
        """
        # 构建URL
        url = self._build_url(endpoint)
        
        # 准备请求头
        request_headers = self._prepare_headers(headers, require_auth)
        
        # 记录请求日志
        self.logger.debug(f"发送{method}请求到: {url}")
        if self.logger.isEnabledFor(logging.DEBUG):
            self.logger.debug(f"请求头: {request_headers}")

        try:
            # 发送请求
            response = self.http_client.request(
                method=method,
                url=url,
                headers=request_headers,
                **kwargs
            )

            # 处理响应
            return self._handle_response(response, expected_status, error_handler)

        except (AuthenticationError, APIException, NetworkError):
            # 重新抛出已知异常
            raise
        except Exception as e:
            # 处理未知异常
            self.logger.error(f"请求异常: {str(e)}")
            raise APIException(f"请求处理异常: {str(e)}") from e

    def get(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送GET请求"""
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送POST请求"""
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送PUT请求"""
        return self._request("PUT", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送DELETE请求"""
        return self._request("DELETE", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送PATCH请求"""
        return self._request("PATCH", endpoint, **kwargs)

    # 便捷方法：不需要认证的请求
    def get_public(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送不需要认证的GET请求"""
        kwargs['require_auth'] = False
        return self.get(endpoint, **kwargs)

    def post_public(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送不需要认证的POST请求"""
        kwargs['require_auth'] = False
        return self.post(endpoint, **kwargs)

    # 便捷方法：原始响应（不自动处理错误）
    def get_raw(self, endpoint: str, **kwargs) -> HTTPResponse:
        """发送GET请求并返回原始响应"""
        url = self._build_url(endpoint)
        headers = self._prepare_headers(kwargs.pop('headers', None), kwargs.pop('require_auth', True))
        return self.http_client.get(url, headers=headers, **kwargs)

    def post_raw(self, endpoint: str, **kwargs) -> HTTPResponse:
        """发送POST请求并返回原始响应"""
        url = self._build_url(endpoint)
        headers = self._prepare_headers(kwargs.pop('headers', None), kwargs.pop('require_auth', True))
        return self.http_client.post(url, headers=headers, **kwargs)

    def set_token(self, token: Optional[str]) -> None:
        """
        设置认证Token

        Args:
            token: JWT Token字符串
        """
        self.header_manager.set_token(token)

    def clear_token(self) -> None:
        """清除认证Token"""
        self.header_manager.clear_token()

    def has_token(self) -> bool:
        """
        检查是否有Token

        Returns:
            bool: 是否有Token
        """
        return self.header_manager.has_token()

    def update_headers(self, headers: Dict[str, str]) -> None:
        """
        更新全局请求头

        Args:
            headers: 要更新的请求头字典
        """
        self.header_manager.update_global_headers(headers)

    def create_request_context(self, **kwargs):
        """
        创建请求上下文

        Args:
            **kwargs: 上下文参数

        Returns:
            RequestContext: 请求上下文管理器
        """
        return self.header_manager.create_request_context(**kwargs)


class PaginatedAPI(BaseAPI):
    """
    支持分页的API基础类

    为需要分页功能的API端点提供统一的分页处理
    """

    def get_paginated(self, 
                     endpoint: str,
                     page: int = 1,
                     page_size: int = 20,
                     **kwargs) -> Dict[str, Any]:
        """
        获取分页数据

        Args:
            endpoint: API端点
            page: 页码（从1开始）
            page_size: 每页大小
            **kwargs: 其他请求参数

        Returns:
            Dict[str, Any]: 包含分页信息的响应数据
        """
        # 添加分页参数
        params = kwargs.get('params', {})
        params.update({
            'page': page,
            'page_size': page_size
        })
        kwargs['params'] = params

        return self.get(endpoint, **kwargs)

    def get_all_pages(self, 
                     endpoint: str,
                     page_size: int = 20,
                     max_pages: Optional[int] = None,
                     **kwargs) -> list:
        """
        获取所有分页数据

        Args:
            endpoint: API端点
            page_size: 每页大小
            max_pages: 最大页数限制
            **kwargs: 其他请求参数

        Returns:
            list: 所有页面的数据列表

        Raises:
            APIException: 当达到最大页数限制时
        """
        all_data = []
        page = 1
        
        while True:
            response = self.get_paginated(endpoint, page, page_size, **kwargs)
            
            # 提取数据（根据实际API响应格式调整）
            page_data = response.get('data', {}).get('items', [])
            if not page_data:
                break
                
            all_data.extend(page_data)
            
            # 检查是否还有更多页面
            pagination = response.get('data', {}).get('pagination', {})
            if not pagination.get('has_next', False):
                break
                
            # 检查最大页数限制
            if max_pages and page >= max_pages:
                self.logger.warning(f"达到最大页数限制: {max_pages}")
                break
                
            page += 1
            
        return all_data