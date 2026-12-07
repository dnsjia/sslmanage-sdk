"""
SSL管理系统 Python SDK

一个功能丰富的Python SDK，用于管理SSL证书、域名、部署任务、监控与AccessKey。

基本用法:
    from sslmanage_sdk import Client

    client = Client(
        base_url="https://your-api.example.com",
        access_key_id="your_access_key_id",
        secret_key="your_secret_key"
    )

    # SSL证书管理
    certificates = client.ssl.list_certificates()

    # 域名提供商管理
    providers = client.domain.list_providers()

    # Agent管理
    agents = client.agent.list_agents()

    # 联系人管理
    contacts = client.contact.list_contacts()

    # 部署管理
    tasks = client.deploy.list_vm_deploy_tasks()

    # 监控管理
    monitors = client.monitor.list_domain_monitors()

    # AccessKey管理
    keys = client.access_key.list_access_keys()
"""

__version__ = "1.1.0"
__author__ = "SSLManage Team"

# 基础异常类，不依赖requests
from .exceptions import (
    SSLManageException,
    SSLManageError,  # 向后兼容
    AuthenticationError,
    PermissionError,
    ValidationError,
    NetworkError,
    APIError,
)

# 数据模型类，不依赖requests
from .domain import DomainProvider, SSLCertificate
from .ssl import SSLManager, CertificateDetail, CertificateLog, RenewStatus, DeploymentSummary
from .agent import Agent
from .contact import Contact, ContactGroup
from .deploy import VMDeployTask, MultiCloudProvider, MultiCloudTask, CloudRegion, LoadBalancer, OssBucket
from .monitor import DomainMonitor, Alert
from .access_key import AccessKey, CreatedAccessKey, AccessKeyUsageLog, AccessKeyManager

# 延迟导入Client类，避免requests依赖问题
def _get_client():
    try:
        from .client import Client
        return Client
    except ImportError as e:
        if "requests" in str(e):
            raise ImportError(
                "requests库未安装。请运行: pip install requests\n"
                "或安装完整SDK: pip install sslmanage-sdk"
            ) from e
        raise

def __getattr__(name):
    if name == "Client":
        return _get_client()
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

# 公开的API
__all__ = [
    # 核心客户端
    'Client',

    # 管理器
    'SSLManager',
    'AccessKeyManager',

    # 异常类
    'SSLManageException',
    'SSLManageError',
    'AuthenticationError',
    'PermissionError',
    'ValidationError',
    'NetworkError',
    'APIError',

    # 数据模型
    'DomainProvider',
    'SSLCertificate',
    'CertificateDetail',
    'CertificateLog',
    'RenewStatus',
    'DeploymentSummary',
    'Agent',
    'Contact',
    'ContactGroup',
    'VMDeployTask',
    'MultiCloudProvider',
    'MultiCloudTask',
    'CloudRegion',
    'LoadBalancer',
    'OssBucket',
    'DomainMonitor',
    'Alert',
    'AccessKey',
    'CreatedAccessKey',
    'AccessKeyUsageLog',
]
