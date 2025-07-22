"""
认证服务实现

提供用户认证相关功能的具体实现。
"""

from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any

from ..interfaces import IAuthService, IHTTPClient, ICryptoService, ITokenStorage, IConfiguration, ILogger
from ..models.auth import UserLoginResponse
from ..models.user import UserInfo
from ..exceptions import AuthenticationError, ValidationError, NetworkError


class AuthService(IAuthService):
    """认证服务实现类"""
    
    def __init__(
        self,
        http_client: IHTTPClient,
        crypto_service: ICryptoService,
        token_storage: ITokenStorage,
        config: IConfiguration,
        logger: ILogger
    ):
        """
        初始化认证服务
        
        Args:
            http_client: HTTP客户端
            crypto_service: 加密服务
            token_storage: 令牌存储
            config: 配置服务
            logger: 日志服务
        """
        self.http_client = http_client
        self.crypto_service = crypto_service
        self.token_storage = token_storage
        self.config = config
        self.logger = logger
    
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        """用户登录"""
        try:
            # 参数验证
            if not username or not password:
                raise ValidationError("用户名和密码不能为空")
            
            # 加密密码
            encrypted_password = self.crypto_service.encrypt(password)
            
            # 构建请求URL
            base_url = self.config.get("api.base_url")
            api_version = self.config.get("api.version", "v1")
            url = f"{base_url}/api/{api_version}/user/login"
            
            # 发送登录请求
            response = await self.http_client.post(
                url=url,
                json={
                    "username": username,
                    "password": encrypted_password,
                    **kwargs
                }
            )
            
            # 解析响应
            data = response.json()
            
            if data.get("errCode") == 0:
                # 登录成功，存储令牌
                token_data = data.get("data", {})
                token = token_data.get("token")
                expires_in = token_data.get("expires_in", 3600)
                
                if token:
                    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
                    self.token_storage.store_token(
                        token=token,
                        expires_at=expires_at,
                        metadata={"username": username}
                    )
                    
                    # 设置HTTP客户端的认证令牌
                    self.http_client.set_auth_token(token)
                
                self.logger.info(f"用户 {username} 登录成功")
                
                return UserLoginResponse.create_success(
                    message="登录成功",
                    token=token,
                    expires_in=expires_in
                )
            else:
                error_msg = data.get("errMsg", "登录失败")
                error_code = str(data.get("errCode", ""))
                
                self.logger.warning(f"用户 {username} 登录失败: {error_msg}")
                
                return UserLoginResponse.create_failure(
                    message=error_msg,
                    error_code=error_code
                )
                
        except Exception as e:
            self.logger.error(f"登录过程中发生异常: {e}")
            return UserLoginResponse.create_failure(
                message=f"登录异常: {str(e)}"
            )
    
    async def logout(self, token: Optional[str] = None) -> UserLoginResponse:
        """用户登出"""
        try:
            # 获取令牌
            current_token = token or self.token_storage.get_token()
            
            if current_token:
                # 构建请求URL
                base_url = self.config.get("api.base_url")
                api_version = self.config.get("api.version", "v1")
                url = f"{base_url}/api/{api_version}/user/logout"
                
                try:
                    # 发送登出请求
                    response = await self.http_client.post(
                        url=url,
                        headers={"Authorization": f"Bearer {current_token}"}
                    )
                    
                    self.logger.info("用户登出成功")
                    
                except NetworkError:
                    # 网络错误时也要清理本地令牌
                    self.logger.warning("登出请求失败，但将清理本地令牌")
            
            # 清理本地令牌
            self.token_storage.remove_token()
            
            return UserLoginResponse.create_success(message="登出成功")
            
        except Exception as e:
            # 即使出现异常，也要清理本地令牌
            self.token_storage.remove_token()
            self.logger.error(f"登出过程中发生异常: {e}")
            
            return UserLoginResponse.create_failure(
                message=f"登出异常: {str(e)}"
            )
    
    async def refresh_token(self, refresh_token: str) -> UserLoginResponse:
        """刷新访问令牌"""
        try:
            # 构建请求URL
            base_url = self.config.get("api.base_url")
            api_version = self.config.get("api.version", "v1")
            url = f"{base_url}/api/{api_version}/auth/refresh"
            
            # 发送刷新请求
            response = await self.http_client.post(
                url=url,
                json={"refresh_token": refresh_token}
            )
            
            # 解析响应
            data = response.json()
            
            if data.get("errCode") == 0:
                # 刷新成功，更新令牌
                token_data = data.get("data", {})
                new_token = token_data.get("token")
                expires_in = token_data.get("expires_in", 3600)
                
                if new_token:
                    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
                    self.token_storage.store_token(
                        token=new_token,
                        expires_at=expires_at
                    )
                    
                    # 更新HTTP客户端的认证令牌
                    self.http_client.set_auth_token(new_token)
                
                self.logger.info("令牌刷新成功")
                
                return UserLoginResponse.create_success(
                    message="令牌刷新成功",
                    token=new_token,
                    expires_in=expires_in
                )
            else:
                error_msg = data.get("errMsg", "令牌刷新失败")
                error_code = str(data.get("errCode", ""))
                
                self.logger.warning(f"令牌刷新失败: {error_msg}")
                
                return UserLoginResponse.create_failure(
                    message=error_msg,
                    error_code=error_code
                )
                
        except Exception as e:
            self.logger.error(f"令牌刷新过程中发生异常: {e}")
            return UserLoginResponse.create_failure(
                message=f"令牌刷新异常: {str(e)}"
            )
    
    async def get_user_info(self, token: str) -> UserInfo:
        """获取用户信息"""
        try:
            # 构建请求URL
            base_url = self.config.get("api.base_url")
            api_version = self.config.get("api.version", "v1")
            url = f"{base_url}/api/{api_version}/user/info"
            
            # 发送请求
            response = await self.http_client.get(
                url=url,
                headers={"Authorization": f"Bearer {token}"}
            )
            
            # 解析响应
            data = response.json()
            
            if data.get("errCode") == 0:
                user_data = data.get("data", {})
                
                return UserInfo(
                    username=user_data.get("username", ""),
                    email=user_data.get("email"),
                    display_name=user_data.get("display_name"),
                    avatar_url=user_data.get("avatar_url"),
                    created_at=user_data.get("created_at"),
                    last_login_at=user_data.get("last_login_at")
                )
            else:
                error_msg = data.get("errMsg", "获取用户信息失败")
                raise AuthenticationError(error_msg)
                
        except Exception as e:
            self.logger.error(f"获取用户信息失败: {e}")
            raise AuthenticationError(f"获取用户信息失败: {str(e)}")
    
    def validate_token(self, token: str) -> bool:
        """验证令牌有效性"""
        if not token:
            return False
        
        # 检查本地存储的令牌是否有效
        stored_token = self.token_storage.get_token()
        if stored_token == token:
            return self.token_storage.is_token_valid()
        
        # 如果令牌不匹配或本地没有令牌，返回False
        return False