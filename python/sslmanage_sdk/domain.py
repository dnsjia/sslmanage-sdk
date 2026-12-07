"""
域名管理模块
"""

from typing import Dict, List, Any, Optional
from .exceptions import SSLManageException


class DomainProvider:
    """域名提供商信息"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self.provider = data.get('provider')
        self.access_key = data.get('accessKey')
        self.secret_key = data.get('secretKey')
        self.status = data.get('status')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class SSLCertificate:
    """SSL证书信息（字段与服务端 ssl_certificate 表一致）"""

    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.certificate_id = data.get('certificateId')
        self.domain = data.get('domain')
        self.status = data.get('status')
        self.expired_at = data.get('expiredAt')
        self.cert_crypto = data.get('certCrypto')
        self.cert_provider = data.get('certProvider')
        self.domain_type = data.get('domainType')
        self.cert_type = data.get('certType')
        self.dns_provider_id = data.get('dnsProviderId')
        self.very_domain = data.get('veryDomain')
        self.email = data.get('email')
        self.remark = data.get('remark')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')

    @property
    def expiry_date(self):
        """到期时间（兼容旧字段名）"""
        return self.expired_at

    def __repr__(self):
        return f"<SSLCertificate {self.domain} id={self.id} status={self.status}>"


class DomainManager:
    """域名管理器"""
    
    def __init__(self, client):
        self._client = client
    
    # ========== 域名提供商管理 ==========
    
    def create_provider(self, name: str, provider: str, access_key: str, secret_key: str) -> bool:
        """
        创建域名提供商
        
        Args:
            name: 提供商名称
            provider: 提供商类型 (如: aliyun, azure等)
            access_key: AccessKey凭证
            secret_key: SecretKey凭证
            
        Returns:
            bool: 创建是否成功
        """
        data = {
            'name': name,
            'provider': provider,
            'accessKey': access_key,
            'secretKey': secret_key
        }
        
        result = self._client.post('/api/v1/domain/provider', data)
        
        return result.get('errCode') == 0
    
    def list_providers(self, page: int = 1, page_size: int = 10, keyword: str = "") -> Dict[str, Any]:
        """
        获取域名提供商列表
        
        Args:
            page: 页码
            page_size: 每页数量
            keyword: 搜索关键词
            
        Returns:
            Dict: 包含域名提供商列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size,
            'keyword': keyword
        }
        
        result = self._client.get('/api/v1/domain/providers', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取域名提供商列表失败: {result.get('errMsg')}")
        
        # 转换提供商列表
        data = result['data']
        if 'items' in data:
            data['providers'] = [DomainProvider(item) for item in data['items']]
        
        return data
    
    def update_provider(self, provider_id: int, name: str = None, provider: str = None, 
                       access_key: str = None, secret_key: str = None) -> bool:
        """
        更新域名提供商
        
        Args:
            provider_id: 提供商ID
            name: 提供商名称 (可选)
            provider: 提供商类型 (可选)
            access_key: AccessKey凭证 (可选)
            secret_key: SecretKey凭证 (可选)
            
        Returns:
            bool: 更新是否成功
        """
        data = {}
        if name is not None:
            data['name'] = name
        if provider is not None:
            data['provider'] = provider
        if access_key is not None:
            data['accessKey'] = access_key
        if secret_key is not None:
            data['secretKey'] = secret_key
        
        result = self._client.put(f'/api/v1/domain/provider/{provider_id}', data)
        
        return result.get('errCode') == 0
    
    def delete_providers(self, provider_ids: List[int]) -> bool:
        """
        删除域名提供商（批量）
        
        Args:
            provider_ids: 提供商ID列表
            
        Returns:
            bool: 删除是否成功
        """
        data = {'ids': provider_ids}
        result = self._client.delete('/api/v1/domain/provider', data)
        
        return result.get('errCode') == 0
    
    # ========== SSL证书管理 ==========
    
    def create_ssl_certificate(self, domain: List[str], dns_provider_id: int, 
                             email: str, cert_crypto: str = "RSA", 
                             cert_provider: str = "letsencrypt", 
                             very_domain: str = "", remark: str = "") -> bool:
        """
        创建SSL证书
        
        Args:
            domain: 域名列表
            dns_provider_id: DNS提供商ID
            email: 邮箱地址
            cert_crypto: 证书加密算法
            cert_provider: 证书服务商
            very_domain: 验证域名
            remark: 备注
            
        Returns:
            bool: 创建是否成功
        """
        data = {
            'domain': domain,
            'dnsProviderId': dns_provider_id,
            'email': email,
            'certCrypto': cert_crypto,
            'certProvider': cert_provider,
            'veryDomain': very_domain,
            'remark': remark
        }
        
        result = self._client.post('/api/v1/domain/ssl/certificate', data)
        
        return result.get('errCode') == 0
    
    def list_ssl_certificates(self, page: int = 1, page_size: int = 10, 
                            keyword: str = "") -> Dict[str, Any]:
        """
        获取SSL证书列表
        
        Args:
            page: 页码
            page_size: 每页数量
            keyword: 搜索关键词
            
        Returns:
            Dict: 包含证书列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size,
            'keyword': keyword
        }
        
        result = self._client.get('/api/v1/domain/ssl/certificates', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取SSL证书列表失败: {result.get('errMsg')}")
        
        # 转换证书列表
        data = result['data']
        if 'items' in data:
            data['certificates'] = [SSLCertificate(cert) for cert in data['items']]
        
        return data
    
    def get_ssl_certificate_challenge(self, domain: str) -> Dict[str, Any]:
        """
        获取域名证书验证信息
        
        Args:
            domain: 域名
            
        Returns:
            Dict: 验证信息
        """
        data = {'domain': domain}
        
        result = self._client.post('/api/v1/domain/ssl/certificate/challenge', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取证书验证信息失败: {result.get('errMsg')}")
        
        return result['data']
    
    def verify_ssl_certificate_dns(self, domain: str, dig: str) -> bool:
        """
        验证域名证书DNS记录
        
        Args:
            domain: 域名
            dig: DNS验证记录
            
        Returns:
            bool: 验证是否成功
        """
        data = {
            'domain': domain,
            'dig': dig
        }
        
        result = self._client.post('/api/v1/domain/ssl/certificate/dnsVerify', data)
        
        return result.get('errCode') == 0
    
    def download_ssl_certificate(self, certificate_id: int,
                                web_server: str = "nginx") -> bytes:
        """
        下载SSL证书

        Args:
            certificate_id: 证书ID
            web_server: Web服务器类型 (nginx, apache, iis, tomcat)

        Returns:
            bytes: 证书压缩包内容
        """
        result = self._client.get('/api/v1/domain/ssl/certificate/download', {
            'id': certificate_id,
            'webServer': web_server,
        })
        self._client.ensure_ok(result, '获取证书下载地址')

        url = result.get('data')
        if not url:
            raise SSLManageException('服务端未返回证书下载地址')
        return self._client.download(url)

    def save_ssl_certificate(self, filename: str, certificate_id: int,
                           web_server: str = "nginx") -> None:
        """
        保存SSL证书到文件

        Args:
            filename: 保存的文件名
            certificate_id: 证书ID
            web_server: Web服务器类型
        """
        cert_data = self.download_ssl_certificate(certificate_id, web_server)

        with open(filename, 'wb') as f:
            f.write(cert_data)
    
    def delete_ssl_certificate(self, certificate_id: int) -> bool:
        """
        删除SSL证书
        
        Args:
            certificate_id: 证书ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': certificate_id}
        
        result = self._client.delete('/api/v1/domain/ssl/certificate', data)
        
        return result.get('errCode') == 0
    
    def list_active_ssl_certificates(self) -> List[SSLCertificate]:
        """
        获取活跃的SSL证书列表
        
        Returns:
            List[SSLCertificate]: 活跃的SSL证书列表
        """
        result = self._client.get('/api/v1/domain/ssl/active/certificates')
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取活跃SSL证书列表失败: {result.get('errMsg')}")
        
        certificates = []
        if isinstance(result['data'], list):
            certificates = [SSLCertificate(cert) for cert in result['data']]
        
        return certificates