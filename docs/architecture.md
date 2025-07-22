# SSLManage SDK 2.0 架构设计文档

## 架构概述

SSLManage SDK 2.0 采用了现代化的软件架构设计，基于以下核心原则：

- **接口抽象**: 通过接口定义契约，实现业务逻辑与具体实现的解耦
- **依赖注入**: 使用IoC容器管理组件依赖关系
- **单一职责**: 每个组件只负责单一功能
- **开闭原则**: 对扩展开放，对修改关闭
- **可测试性**: 通过依赖注入和接口抽象提高代码可测试性

## 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    客户端层 (Client Layer)                    │
├─────────────────────────────────────────────────────────────┤
│  SSLManageClient  │  SSLManageClientBuilder  │  Legacy Client │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                   服务容器层 (Container Layer)                │
├─────────────────────────────────────────────────────────────┤
│                    ServiceContainer                         │
│           (依赖注入容器 - Dependency Injection)               │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    接口层 (Interface Layer)                  │
├─────────────────────────────────────────────────────────────┤
│ IAuthService │ IHTTPClient │ ICryptoService │ ITokenStorage  │
│ IConfiguration │ ILogger │ ... (其他接口)                   │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                   核心实现层 (Core Layer)                     │
├─────────────────────────────────────────────────────────────┤
│ AuthService │ AsyncHTTPClient │ CryptoService │ TokenStorage │
│ Configuration │ Logger │ ... (具体实现)                     │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                   模型层 (Model Layer)                       │
├─────────────────────────────────────────────────────────────┤
│  UserLoginResponse │ UserInfo │ BaseResponse │ HTTPResponse  │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                   异常层 (Exception Layer)                   │
├─────────────────────────────────────────────────────────────┤
│ AuthenticationError │ NetworkError │ ValidationError │ ...  │
└─────────────────────────────────────────────────────────────┘
```

## 核心组件详解

### 1. 服务容器 (ServiceContainer)

服务容器是整个架构的核心，负责管理所有组件的生命周期和依赖关系。

**主要功能:**
- 服务注册和解析
- 依赖注入
- 单例模式支持
- 工厂模式支持

**设计模式:**
- IoC (Inversion of Control)
- 工厂模式
- 单例模式

```python
class ServiceContainer:
    def register(self, interface: Type[T], implementation: Any, singleton: bool = True) -> None
    def get(self, interface: Type[T]) -> T
    def has(self, interface: Type) -> bool
```

### 2. 接口层 (Interface Layer)

接口层定义了所有核心功能的契约，实现了业务逻辑与具体实现的解耦。

#### IAuthService - 认证服务接口
```python
class IAuthService(ABC):
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse
    async def logout(self, token: Optional[str] = None) -> UserLoginResponse
    async def refresh_token(self, refresh_token: str) -> UserLoginResponse
    async def get_user_info(self, token: str) -> UserInfo
    def validate_token(self, token: str) -> bool
```

#### IHTTPClient - HTTP客户端接口
```python
class IHTTPClient(ABC):
    async def request(self, method: str, url: str, **kwargs) -> HTTPResponse
    async def get(self, url: str, **kwargs) -> HTTPResponse
    async def post(self, url: str, **kwargs) -> HTTPResponse
    def set_auth_token(self, token: str) -> None
```

#### ICryptoService - 加密服务接口
```python
class ICryptoService(ABC):
    def encrypt(self, data: str, key: Optional[str] = None) -> str
    def decrypt(self, encrypted_data: str, key: Optional[str] = None) -> str
    def hash(self, data: str, algorithm: str = "sha256") -> str
    def generate_key(self, length: int = 32) -> str
```

#### ITokenStorage - 令牌存储接口
```python
class ITokenStorage(ABC):
    def store_token(self, token: str, expires_at: Optional[datetime] = None, metadata: Optional[Dict[str, Any]] = None) -> None
    def get_token(self) -> Optional[str]
    def remove_token(self) -> None
    def is_token_valid(self) -> bool
```

#### IConfiguration - 配置管理接口
```python
class IConfiguration(ABC):
    def get(self, key: str, default: Any = None) -> Any
    def set(self, key: str, value: Any) -> None
    def load_from_file(self, file_path: str) -> None
    def load_from_env(self, prefix: str = "") -> None
```

### 3. 核心实现层 (Core Layer)

核心实现层提供了接口的具体实现，可以根据需要替换不同的实现。

#### AuthService - 认证服务实现
- 处理用户登录/登出逻辑
- 管理令牌生命周期
- 集成加密和存储服务

#### AsyncHTTPClient - 异步HTTP客户端
- 基于aiohttp的异步HTTP实现
- 支持重试机制
- 自动错误处理

#### CryptoService - 加密服务实现
- 支持多种加密算法
- 密码安全传输
- 数字签名验证

#### TokenStorage - 令牌存储实现
- MemoryTokenStorage: 内存存储
- FileTokenStorage: 文件存储
- 支持扩展其他存储方式

#### Configuration - 配置管理实现
- 支持多种配置源
- 层级配置结构
- 配置验证

### 4. 数据流向

```
用户请求 → 客户端 → 服务容器 → 接口层 → 核心实现层 → 外部服务
                                                    ↓
响应数据 ← 客户端 ← 服务容器 ← 接口层 ← 核心实现层 ← 外部服务
```

## 设计原则应用

### 1. SOLID原则

**单一职责原则 (SRP)**
- 每个服务只负责单一功能
- AuthService只处理认证相关逻辑
- HTTPClient只处理HTTP通信

**开闭原则 (OCP)**
- 通过接口抽象对扩展开放
- 可以添加新的实现而不修改现有代码

**里氏替换原则 (LSP)**
- 所有实现都可以替换其接口
- 不同的存储实现可以互相替换

**接口隔离原则 (ISP)**
- 接口设计精简，只包含必要方法
- 客户端不依赖不需要的接口

**依赖倒置原则 (DIP)**
- 高层模块不依赖低层模块
- 都依赖于抽象接口

### 2. 依赖注入模式

```python
# 构造函数注入
class AuthService(IAuthService):
    def __init__(
        self,
        http_client: IHTTPClient,
        crypto_service: ICryptoService,
        token_storage: ITokenStorage,
        config: IConfiguration,
        logger: ILogger
    ):
        # 依赖通过构造函数注入
```

### 3. 工厂模式

```python
# 服务容器中的工厂函数
self.register(IAuthService, lambda c: AuthService(
    http_client=c.get(IHTTPClient),
    crypto_service=c.get(ICryptoService),
    token_storage=c.get(ITokenStorage),
    config=c.get(IConfiguration),
    logger=c.get(ILogger)
))
```

## 扩展性设计

### 1. 插件机制

通过服务容器可以轻松替换任何组件：

```python
# 注册自定义HTTP客户端
container.register(IHTTPClient, CustomHTTPClient())

# 注册自定义存储
container.register(ITokenStorage, RedisTokenStorage())
```

### 2. 配置驱动

通过配置可以控制组件行为：

```yaml
storage:
  type: "redis"  # 可以是 memory, file, redis
  redis_url: "redis://localhost:6379"

http:
  timeout: 30
  max_retries: 3
  use_proxy: true
```

### 3. 中间件支持

可以通过装饰器模式添加中间件：

```python
class LoggingHTTPClient(IHTTPClient):
    def __init__(self, wrapped_client: IHTTPClient, logger: ILogger):
        self.wrapped_client = wrapped_client
        self.logger = logger
    
    async def request(self, method: str, url: str, **kwargs) -> HTTPResponse:
        self.logger.info(f"发送 {method} 请求到 {url}")
        response = await self.wrapped_client.request(method, url, **kwargs)
        self.logger.info(f"收到响应: {response.status_code}")
        return response
```

## 异步架构

### 1. 异步优先设计

所有核心接口都支持异步操作：
- 提高I/O密集型操作的性能
- 支持并发请求处理
- 兼容现代Python异步生态

### 2. 同步兼容性

提供同步包装器确保向后兼容：

```python
def sync_wrapper(async_func):
    def wrapper(*args, **kwargs):
        return asyncio.run(async_func(*args, **kwargs))
    return wrapper
```

## 测试架构

### 1. 模拟服务

通过接口抽象可以轻松创建模拟实现：

```python
class MockAuthService(IAuthService):
    async def login(self, username: str, password: str, **kwargs) -> UserLoginResponse:
        # 模拟登录逻辑
        return UserLoginResponse.create_success("登录成功", "mock_token")
```

### 2. 集成测试

通过依赖注入可以进行不同层次的测试：

```python
# 单元测试 - 使用模拟依赖
auth_service = AuthService(
    http_client=MockHTTPClient(),
    crypto_service=MockCryptoService(),
    # ...
)

# 集成测试 - 使用真实依赖
client = SSLManageClient("https://test-api.com")
```

## 性能考虑

### 1. 异步I/O
- 所有网络请求都是异步的
- 支持并发操作
- 减少阻塞时间

### 2. 连接池
- HTTP客户端使用连接池
- 复用TCP连接
- 减少连接开销

### 3. 缓存机制
- 配置缓存
- 令牌缓存
- 减少重复计算

## 安全架构

### 1. 加密传输
- 所有敏感数据加密传输
- 支持多种加密算法
- 密钥管理

### 2. 令牌安全
- 安全的令牌存储
- 自动过期处理
- 刷新令牌机制

### 3. 配置安全
- 敏感配置加密存储
- 环境变量隔离
- 权限控制

这种架构设计确保了SDK的高度可扩展性、可维护性和可测试性，同时保持了良好的性能和安全性。