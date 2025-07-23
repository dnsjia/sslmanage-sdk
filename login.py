# import requests
# import logging
# import time  # 添加缺失的time导入
# from typing import Optional, Dict, Any
# from urllib.parse import urlparse
# from src.sslmanage.crypto import CryptoService
# from src.sslmanage.exceptions import AuthenticationError, NetworkError, SDKException, APIException
#
# __version__ = "1.0.0"
#
#
# # 登录接口的统一响应结构
# class UserLoginResponse:
#     """
#     登录响应结果封装类
#
#     :param success: 登录是否成功
#     :type success: bool
#     :param message: 登录结果描述信息
#     :type message: str
#     """
#     def __init__(self, success: bool, message: str):
#         self.success = success
#         self.message = message
#
#     def to_dict(self) -> Dict[str, Any]:
#         """
#         将响应结果转换为字典
#
#         :return: 包含success和message的字典
#         :rtype: Dict[str, Any]
#         """
#         return {
#             "success": self.success,
#             "message": self.message,
#         }
#
# class UserLoginSDK:
#     """
#     用户登录SDK，提供安全的用户认证和会话管理功能
#
#     该SDK实现了以下核心功能：
#     - 用户登录认证（密码加密传输）
#     - Token自动管理（存储、过期检查）
#     - 用户信息获取
#     - 安全登出
#
#     所有网络请求均使用HTTPS协议，并支持自定义加密服务和日志配置。
#     """
#     def __init__(self, base_url: str, api_version: str = "v1", timeout: int = 10, max_retries: int = 3, session: Optional[requests.Session] = None, crypto_service: Optional[CryptoService] = None, logger: Optional[logging.Logger] = None):
#         self.api_version = api_version
#         self.logger = logger or logging.getLogger(__name__)
#         self.max_retries = max_retries if isinstance(max_retries, int) and max_retries > 0 else 3
#         """
#         初始化 UserLoginSDK
#
#         :param base_url: 后端服务地址，必须以https开头，例如: https://api.example.com
#         :param timeout: 请求超时时间(秒)，默认10秒
#         :param max_retries: 网络请求最大重试次数，默认3次
#         :param session: 可选的requests.Session实例，用于自定义HTTP客户端配置
#         """
#         # 验证base_url格式
#         if not base_url.startswith('https://'):
#             raise ValueError("base_url必须使用HTTPS协议以确保安全通信")
#         try:
#             parsed_url = urlparse(base_url)
#             if not parsed_url.netloc:
#                 raise ValueError("base_url格式无效，缺少域名")
#         except Exception as e:
#             raise ValueError(f"base_url格式验证失败: {str(e)}")
#
#         if not isinstance(timeout, int) or timeout <= 0:
#             raise ValueError("超时时间必须为正整数")
#         if not isinstance(api_version, str) or not api_version.strip():
#             raise ValueError("API版本必须为非空字符串")
#
#         self.base_url = base_url.rstrip("/")
#         self.api_version = api_version.strip()
#         self.timeout = timeout
#         self.session = session or requests.Session()  # 支持依赖注入
#         # 配置请求重试
#         if self.max_retries > 0:
#             from requests.adapters import HTTPAdapter
#             from urllib3.util.retry import Retry
#             retry_strategy = Retry(
#                 total=self.max_retries,
#                 backoff_factor=0.5,
#                 status_forcelist=[429, 500, 502, 503, 504]
#             )
#             adapter = HTTPAdapter(max_retries=retry_strategy)
#             self.session.mount("https://", adapter)
#             self.session.mount("http://", adapter)
#         self.crypto_service = crypto_service or CryptoService()  # 注入加密服务
#         self._token = None
#         self._token_expires_at = None
#
#     def login(self, username: str, password: str) -> UserLoginResponse:
#         """
#         用户登录接口
#
#         :param username: 用户名
#         :param password: 密码
#         :return: 登录结果
#         """
#         if not username or not password:
#             raise ValueError("用户名和密码不能为空")
#         url = f"{self.base_url}/api/{self.api_version}/user/login"
#         payload = {
#             "username": username,
#             "password": self.crypto_service.encrypt(password)
#         }
#
#         try:
#             response = self.session.post(url, json=payload, timeout=self.timeout)
#             response.raise_for_status()
#             data = response.json()
#
#             if data.get("errCode") == 0:
#                 # 存储Token和过期时间（假设响应包含expires_in字段，单位为秒）
#                 self._token = data.get("data", {}).get("token")
#                 expires_in = data.get("data", {}).get("expires_in", 3600)
#                 self._token_expires_at = time.time() + expires_in
#             # 不向用户暴露Token，仅内部存储
#                 return UserLoginResponse(
#                     success=True,
#                     message="登录成功"
#                 )
#             else:
#                 return UserLoginResponse(
#                     success=False,
#                     message=data.get("errMsg", "登录失败")
#                 )
#         except requests.exceptions.RequestException as e:
#             self.logger.error(f"登录请求失败: {str(e)}")
#             raise NetworkError(f"网络请求失败: {str(e)}") from e
#
#     def _get_headers(self) -> Dict[str, str]:
#         """
#         获取请求头信息
#
#         :return: 包含认证信息的请求头字典
#         :rtype: Dict[str, str]
#         """
#         headers = {
#             "Content-Type": "application/json",
#             "User-Agent": f"UserLoginSDK/{__version__}"
#         }
#         if self._token:
#             headers["token"] = f"jwt {self._token}"
#         return headers
#
#     def _check_token_validity(self) -> bool:
#         """检查Token是否有效"""
#         if not self._token:
#             self.logger.debug("Token不存在，验证失败")
#             return False
#         if time.time() >= self._token_expires_at:
#             self.logger.info("Token已过期，自动清除")
#             self._token = None
#             self._token_expires_at = None
#             return False
#         self.logger.debug("Token验证通过")
#         return True
#
#     def get_user_info(self) -> Dict[str, Any]:
#         """
#         获取用户信息(示例接口)
#
#         :return: 用户信息字典
#         :raises AuthenticationError: 当Token无效或过期时
#         :raises NetworkError: 网络请求失败时
#         :raises APIException: API返回错误时  # 修正异常名称
#         """
#         if not self._check_token_validity():
#             raise AuthenticationError("Token无效或已过期，请重新登录")
#
#         url = f"{self.base_url}/api/{self.api_version}/user/info"
#         headers = self._get_headers()
#
#         try:
#             response = self.session.get(url, headers=headers, timeout=self.timeout)
#             response.raise_for_status()
#             data = response.json()
#
#             if data.get("errCode") == 0:
#                 return data.get("data", {})
#             else:
#                 self.logger.error(f"API错误 [{data.get('errCode')}]: {data.get('errMsg', '未知错误')}")
#                 raise APIException(f"API错误 [{data.get('errCode')}]: {data.get('errMsg', '未知错误')}")
#         except requests.exceptions.RequestException as e:
#             raise NetworkError(f"网络请求失败: {str(e)}")
#
#     def logout(self) -> UserLoginResponse:
#         """
#         用户登出
#
#         :return: 登出结果
#         """
#         if not self._token:
#             return UserLoginResponse(success=True, message="未登录或Token已失效")
#
#         url = f"{self.base_url}/api/{self.api_version}/user/logout"
#         headers = self._get_headers()
#
#         try:
#             response = self.session.post(url, headers=headers, timeout=self.timeout)
#             # 无论后端返回什么状态，都清除本地Token
#             self._token = None
#             self._token_expires_at = None
#             print(response.json())
#             if response.status_code in (200, 401):
#                 return UserLoginResponse(success=True, message="登出成功")
#             else:
#                 return UserLoginResponse(success=False, message=f"登出失败: HTTP {response.status_code}")
#         except requests.exceptions.RequestException as e:
#             # 网络异常时仍清除本地Token
#             self._token = None
#             self._token_expires_at = None
#             return UserLoginResponse(success=False, message=f"网络错误: {str(e)}")
#
#
# if __name__ == "__main__":
#     # 初始化 SDK，配置后端地址
#     try:
#         ssl = UserLoginSDK(base_url="https://ssl.dnsjia.com", timeout=15, max_retries=3)
#         # 用户只需传入用户名和密码
#         result = ssl.login(username="", password="")
#         print(result.to_dict())
#
#         if result.success:
#             # 登录成功后调用其他接口
#             try:
#                 user_info = ssl.get_user_info()
#                 print("用户信息:", user_info)
#
#                 # 登出
#                 logout_result = ssl.logout()
#                 print(logout_result.to_dict())
#
#             except AuthenticationError as e:
#                 print(f"认证错误: {e}")
#             except (NetworkError, APIException) as e:  # 修正异常名称
#                 print(f"接口调用错误: {e}")
#     except (ValueError, SDKException) as e:
#         print(f"初始化失败: {e}")
