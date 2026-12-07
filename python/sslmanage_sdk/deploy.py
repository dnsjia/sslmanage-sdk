"""
部署管理模块
"""

from typing import Dict, List, Any, Optional
from .exceptions import SSLManageException


class VMDeployTask:
    """虚拟机部署任务"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.task_id = data.get('taskId')
        self.task_name = data.get('taskName')
        self.domain_id = data.get('domainId')
        self.web_server = data.get('webServer')
        self.binary_path = data.get('binaryPath')
        self.config_path = data.get('configPath')
        self.working_dir = data.get('workingDir')
        self.service_name = data.get('serviceName')
        self.enable_initial_https = data.get('enableInitialHttps')
        self.initial_http_port = data.get('initialHttpPort')
        self.initial_https_port = data.get('initialHttpsPort')
        self.confirmed_shared_sites = data.get('confirmedSharedSites')
        self.shared_site_domains = data.get('sharedSiteDomains')
        self.iis_site_name = data.get('iisSiteName')
        self.iis_binding_information = data.get('iisBindingInformation')
        self.iis_expected_thumbprint = data.get('iisExpectedThumbprint')
        self.k8s_namespace = data.get('k8sNamespace')
        self.k8s_secret_name = data.get('k8sSecretName')
        self.k8s_sni = data.get('k8sSni')
        self.k8s_credential_id = data.get('k8sCredentialId')
        self.k8s_expected_fingerprint = data.get('k8sExpectedFingerprint')
        self.private_key_path = data.get('privateKeyPath')
        self.cert_path = data.get('certPath')
        self.cert_chain_path = data.get('certChainPath')
        self.command = data.get('command')
        self.agent_id = data.get('agentId')
        self.status = data.get('status')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class MultiCloudProvider:
    """多云提供商"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self.provider = data.get('provider')  # aliyun, tencent, aws, azure
        self.access_key = data.get('accessKey')
        self.secret_key = data.get('secretKey')
        self.status = data.get('status')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class MultiCloudTask:
    """多云部署任务"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.task_id = data.get('taskId')
        self.task_name = data.get('taskName')
        self.cert_id = data.get('certId')
        self.domain = data.get('domain')
        self.provider = data.get('provider')
        self.product = data.get('product')
        self.region_id = data.get('regionId')
        self.secret_id = data.get('secretId')
        self.resource_id = data.get('resourceId')
        self.resource_name = data.get('resourceName')
        self.load_balancer_id = data.get('loadBalancerId') or data.get('resourceId')
        self.load_balancer_name = data.get('loadBalancerName') or data.get('resourceName')
        self.listener_id = data.get('listenerId')
        self.listener_port = data.get('listenerPort')
        self.ext_domain = data.get('extDomain')
        self.last_cert_id = data.get('lastCertId')
        self.ext_domain_cert_id = data.get('extDomainCertId')
        self.is_ext_domain = data.get('isExtDomain')
        self.bucket = data.get('bucket')  # OSS任务特有
        self.enabled = data.get('enabled')
        self.retry_count = data.get('retryCount')
        self.failed_reason = data.get('failedReason')
        self.status = data.get('status')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class CloudRegion:
    """云服务商地域"""
    
    def __init__(self, data: Dict[str, Any]):
        self.region_id = data.get('regionId')
        self.endpoint = data.get('endpoint')
        self.local_name = data.get('localName')


class LoadBalancer:
    """负载均衡器"""
    
    def __init__(self, data: Dict[str, Any]):
        self.region_id = data.get('regionId')
        self.description = data.get('description')
        self.listener_port = data.get('listenerPort')
        self.status = data.get('status')
        self.server_certificate_id = data.get('serverCertificateId')
        self.load_balancer_id = data.get('loadBalancerId')
        self.load_balancer_name = data.get('loadBalancerName')
        self.domain_name = data.get('domainName')
        self.expire_time = data.get('expireTime')
        self.listener_id = data.get('listenerId')
        self.extension_domains = data.get('extensionDomains', [])


class OssBucket:
    """OSS存储桶"""
    
    def __init__(self, data: Dict[str, Any]):
        self.name = data.get('name')
        self.create_date = data.get('createDate')
        self.region = data.get('region')
        self.storage_class = data.get('storageClass')


_VM_FIELD_ALIASES = {
    'web_server': 'webServer',
    'binary_path': 'binaryPath',
    'config_path': 'configPath',
    'working_dir': 'workingDir',
    'service_name': 'serviceName',
    'enable_initial_https': 'enableInitialHttps',
    'initial_http_port': 'initialHttpPort',
    'initial_https_port': 'initialHttpsPort',
    'confirmed_shared_sites': 'confirmedSharedSites',
    'shared_site_domains': 'sharedSiteDomains',
    'iis_site_name': 'iisSiteName',
    'iis_binding_information': 'iisBindingInformation',
    'iis_expected_thumbprint': 'iisExpectedThumbprint',
    'k8s_namespace': 'k8sNamespace',
    'k8s_secret_name': 'k8sSecretName',
    'k8s_sni': 'k8sSni',
    'k8s_credential_id': 'k8sCredentialId',
    'k8s_expected_fingerprint': 'k8sExpectedFingerprint',
}


def _apply_vm_kwargs(data: Dict[str, Any], kwargs: Dict[str, Any]) -> None:
    for key, value in kwargs.items():
        if value is None:
            continue
        mapped = _VM_FIELD_ALIASES.get(key, key)
        data[mapped] = value


class DeployManager:
    """部署管理器"""
    
    def __init__(self, client):
        self._client = client
    
    # ========== 虚拟机部署管理 ==========
    
    def create_vm_deploy_task(self, domain_id: int, task_name: str, private_key_path: str = "",
                             cert_path: str = "", cert_chain_path: str = "", command: str = "",
                             agent_id: int = 0, **kwargs) -> bool:
        """
        创建虚拟机部署任务（支持 IIS / K8s / 站点发现 / 首次启用 HTTPS 扩展字段）
        """
        data: Dict[str, Any] = {
            'domainId': domain_id,
            'taskName': task_name,
            'privateKeyPath': private_key_path,
            'certPath': cert_path,
            'certChainPath': cert_chain_path,
            'command': command,
            'agentId': agent_id,
        }
        _apply_vm_kwargs(data, kwargs)

        result = self._client.post('/api/v1/deploy/vm', data)

        return result.get('errCode') == 0
    
    def list_vm_deploy_tasks(self, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取虚拟机部署任务列表
        
        Args:
            page: 页码
            page_size: 每页数量
            
        Returns:
            Dict: 包含任务列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size
        }
        
        result = self._client.get('/api/v1/deploy/vm', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取虚拟机部署任务列表失败: {result.get('errMsg')}")
        
        data = result['data']
        if 'items' in data:
            data['tasks'] = [VMDeployTask(task) for task in data['items']]
        
        return data
    
    def update_vm_deploy_task(self, task_id: int, task_name: str = None, 
                             private_key_path: str = None, cert_path: str = None,
                             cert_chain_path: str = None, command: str = None,
                             **kwargs) -> bool:
        """
        更新虚拟机部署任务（支持 IIS / K8s / 站点发现 / 首次启用 HTTPS 扩展字段）
        """
        data: Dict[str, Any] = {}
        if task_name is not None:
            data['taskName'] = task_name
        if private_key_path is not None:
            data['privateKeyPath'] = private_key_path
        if cert_path is not None:
            data['certPath'] = cert_path
        if cert_chain_path is not None:
            data['certChainPath'] = cert_chain_path
        if command is not None:
            data['command'] = command
        _apply_vm_kwargs(data, kwargs)

        result = self._client.put(f'/api/v1/deploy/vm/{task_id}', data)

        return result.get('errCode') == 0
    
    def delete_vm_deploy_task(self, task_id: int) -> bool:
        """
        删除虚拟机部署任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': task_id}
        result = self._client.delete('/api/v1/deploy/vm', data)
        
        return result.get('errCode') == 0
    
    # ========== 多云提供商管理 ==========
    
    def list_multi_cloud_providers(self) -> List[MultiCloudProvider]:
        """
        获取多云提供商列表
        
        Returns:
            List[MultiCloudProvider]: 多云提供商列表
        """
        result = self._client.get('/api/v1/deploy/multi/cloud')
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取多云提供商列表失败: {result.get('errMsg')}")
        
        providers = []
        if isinstance(result['data'], list):
            providers = [MultiCloudProvider(item) for item in result['data']]
        
        return providers
    
    def create_multi_cloud_provider(self, name: str, provider: str, access_key: str, 
                                   secret_key: str) -> bool:
        """
        创建多云提供商
        
        Args:
            name: 提供商名称
            provider: 提供商类型 (aliyun, tencent, aws, azure)
            access_key: AccessKey
            secret_key: SecretKey
            
        Returns:
            bool: 创建是否成功
        """
        data = {
            'name': name,
            'provider': provider,
            'accessKey': access_key,
            'secretKey': secret_key
        }
        
        result = self._client.post('/api/v1/deploy/multi/cloud', data)
        
        return result.get('errCode') == 0
    
    def update_multi_cloud_provider(self, provider_id: int, **kwargs) -> bool:
        """
        更新多云提供商
        
        Args:
            provider_id: 提供商ID
            **kwargs: 更新的字段
            
        Returns:
            bool: 更新是否成功
        """
        result = self._client.put(f'/api/v1/deploy/multi/cloud/{provider_id}', kwargs)
        
        return result.get('errCode') == 0
    
    def delete_multi_cloud_provider(self, provider_id: int) -> bool:
        """
        删除多云提供商
        
        Args:
            provider_id: 提供商ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': provider_id}
        result = self._client.delete('/api/v1/deploy/multi/cloud', data)
        
        return result.get('errCode') == 0
    
    def get_multi_cloud_resource(self, provider: str, product: str, secret_id: int, 
                                region_id: str) -> Dict[str, Any]:
        """
        获取多云资源
        
        Args:
            provider: 提供商
            product: 产品类型
            secret_id: 凭证ID
            region_id: 地域ID
            
        Returns:
            Dict: 资源信息
        """
        data = {
            'provider': provider,
            'product': product,
            'secretId': secret_id,
            'regionId': region_id
        }
        
        result = self._client.post('/api/v1/deploy/multi/cloud/resource', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取多云资源失败: {result.get('errMsg')}")
        
        return result['data']
    
    def get_multi_cloud_oss_resource(self, provider: str, secret_id: int, 
                                    region_id: str) -> List[OssBucket]:
        """
        获取多云OSS资源
        
        Args:
            provider: 提供商
            secret_id: 凭证ID
            region_id: 地域ID
            
        Returns:
            List[OssBucket]: OSS资源列表
        """
        data = {
            'provider': provider,
            'secretId': secret_id,
            'regionId': region_id
        }
        
        result = self._client.post('/api/v1/deploy/multi/cloud/oss/resource', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取多云OSS资源失败: {result.get('errMsg')}")
        
        buckets = []
        if isinstance(result['data'], list):
            buckets = [OssBucket(bucket) for bucket in result['data']]
        
        return buckets
    
    def list_cloud_regions(self, provider: str, secret_id: int) -> List[CloudRegion]:
        """
        获取云服务商地域列表
        
        Args:
            provider: 提供商
            secret_id: 凭证ID
            
        Returns:
            List[CloudRegion]: 地域列表
        """
        data = {
            'provider': provider,
            'secretId': secret_id
        }
        
        result = self._client.post('/api/v1/deploy/multi/cloud/regions', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取云服务商地域列表失败: {result.get('errMsg')}")
        
        regions = []
        if isinstance(result['data'], list):
            regions = [CloudRegion(region) for region in result['data']]
        
        return regions
    
    # ========== 统一云产品部署管理 ==========

    def create_cloud_task(self, cert_id: int, product: str, provider: str,
                          region_id: str, task_name: str, secret_id: int,
                          resource_id: str, resource_name: str = "",
                          listener_id: str = "", listener_port: int = 0,
                          ext_domain: str = "") -> Dict[str, Any]:
        """创建统一云产品部署任务 (POST /api/v1/deploy/multi/cloud/task)"""
        data: Dict[str, Any] = {
            'certId': cert_id,
            'product': product,
            'provider': provider,
            'regionId': region_id,
            'taskName': task_name,
            'secretId': secret_id,
            'resourceId': resource_id,
        }
        if resource_name:
            data['resourceName'] = resource_name
        if listener_id:
            data['listenerId'] = listener_id
        if listener_port:
            data['listenerPort'] = listener_port
        if ext_domain:
            data['extDomain'] = ext_domain

        result = self._client.post('/api/v1/deploy/multi/cloud/task', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"创建云产品部署任务失败: {result.get('errMsg')}")
        return result.get('data') or {}

    def list_cloud_tasks(self, page: int = 1, page_size: int = 10,
                         keyword: str = "", product: str = "",
                         provider: str = "", status: str = "") -> Dict[str, Any]:
        """分页获取统一云产品部署任务列表 (GET /api/v1/deploy/multi/cloud/tasks)"""
        params: Dict[str, Any] = {'page': page, 'pageSize': page_size}
        if keyword:
            params['keyword'] = keyword
        if product:
            params['product'] = product
        if provider:
            params['provider'] = provider
        if status:
            params['status'] = status

        result = self._client.get('/api/v1/deploy/multi/cloud/tasks', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取云产品部署任务列表失败: {result.get('errMsg')}")

        data = result.get('data') or {}
        if 'items' in data and isinstance(data['items'], list):
            data['tasks'] = [MultiCloudTask(task) for task in data['items']]
        return data

    def update_cloud_task(self, task_id: str, **kwargs) -> bool:
        """更新统一云产品部署任务 (PUT /api/v1/deploy/multi/cloud/task/{task_id})"""
        result = self._client.put(f'/api/v1/deploy/multi/cloud/task/{task_id}', kwargs)
        return result.get('errCode') == 0
    
    # ========== 任务管理 ==========
    
    def update_task_status(self, task_id: str, enabled: bool, product: str) -> bool:
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            enabled: 是否启用
            product: 产品类型
            
        Returns:
            bool: 更新是否成功
        """
        data = {
            'taskId': task_id,
            'enabled': enabled,
            'product': product
        }
        
        result = self._client.put('/api/v1/deploy/multi/cloud/task/status', data)
        
        return result.get('errCode') == 0
    
    def update_task_name(self, task_id: str, task_name: str, product: str) -> bool:
        """
        更新任务名称
        
        Args:
            task_id: 任务ID
            task_name: 新任务名称
            product: 产品类型
            
        Returns:
            bool: 更新是否成功
        """
        data = {
            'taskId': task_id,
            'taskName': task_name,
            'product': product
        }
        
        result = self._client.put('/api/v1/deploy/multi/cloud/task/name', data)
        
        return result.get('errCode') == 0
    
    def delete_task(self, task_id: str, product: str) -> bool:
        """
        删除任务
        
        Args:
            task_id: 任务ID
            product: 产品类型
            
        Returns:
            bool: 删除是否成功
        """
        data = {
            'taskId': task_id,
            'product': product
        }
        result = self._client.delete('/api/v1/deploy/multi/cloud/task', data)
        
        return result.get('errCode') == 0
    
    def retry_task(self, task_id: str, product: str) -> Dict[str, Any]:
        """重试部署任务 (POST /api/v1/deploy/retry)"""
        result = self._client.post('/api/v1/deploy/retry', {'taskId': task_id, 'product': product})
        if result.get('errCode') != 0:
            raise SSLManageException(f"重试部署任务失败: {result.get('errMsg')}")
        return result.get('data') or {}

    def list_deploy_events(self, task_id: str) -> List[Dict[str, Any]]:
        """获取部署事件列表 (GET /api/v1/deploy/events/{task_id})"""
        result = self._client.get(f'/api/v1/deploy/events/{task_id}')
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取部署事件失败: {result.get('errMsg')}")

        data = result.get('data')
        return data if isinstance(data, list) else []

    def get_deploy_events(self, task_id: str) -> List[Dict[str, Any]]:
        """获取部署事件列表（兼容别名）"""
        return self.list_deploy_events(task_id)