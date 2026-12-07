"""
SSL证书管理模块

提供证书申请、查询、续签、部署查询、下载等完整能力，对应客户端 `client.ssl`。
"""

from typing import Dict, List, Any, Optional

from .domain import SSLCertificate


class CertificateDetail(SSLCertificate):
    """SSL证书详情（包含证书内容与部署统计）"""

    def __init__(self, data: Dict[str, Any]):
        super().__init__(data)
        self.certificate_id = data.get('certificateId')
        self.days_until_expiry = data.get('daysUntilExpiry')
        self.private_key = data.get('privateKey')
        self.certificate = data.get('certificate')
        self.issuer_certificate = data.get('issuerCertificate')
        self.deployment_count = data.get('deploymentCount')

    def __repr__(self):
        return f"<CertificateDetail id={self.id} domain={self.domain} status={self.status}>"


class CertificateLog:
    """证书操作日志"""

    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.certificate_id = data.get('certificateId')
        self.domain = data.get('domain')
        self.action = data.get('action')
        self.status = data.get('status')
        self.message = data.get('message')
        self.created_at = data.get('createdAt')

    def __repr__(self):
        return f"<CertificateLog {self.action} {self.status} {self.created_at}>"


class RenewStatus:
    """证书续签状态"""

    def __init__(self, data: Dict[str, Any]):
        self.can_renew = data.get('canRenew')
        self.reason = data.get('reason')
        self.days_until_expiry = data.get('daysUntilExpiry')
        self.today_failed_count = data.get('todayFailedCount')
        self.max_retry_per_day = data.get('maxRetryPerDay')
        self.status = data.get('status')

    def __repr__(self):
        return f"<RenewStatus can_renew={self.can_renew} status={self.status}>"


class DeploymentSummary:
    """证书部署摘要"""

    def __init__(self, data: Dict[str, Any]):
        self.task_id = data.get('taskId')
        self.product = data.get('product')
        self.provider = data.get('provider')
        self.task_name = data.get('taskName')
        self.resource_id = data.get('resourceId')
        self.region = data.get('region')
        self.status = data.get('status')
        self.last_update = data.get('lastUpdate')

    def __repr__(self):
        return f"<DeploymentSummary {self.provider}/{self.product} {self.status}>"


class SSLManager:
    """SSL证书管理器"""

    def __init__(self, client):
        self._client = client

    def create_certificate(self, domain: List[str], dns_provider_id: int, email: str,
                           cert_crypto: str = "RSA", cert_provider: str = "letsencrypt",
                           very_domain: str = "", remark: str = "",
                           csr: Optional[str] = None, csr_key: Optional[str] = None) -> bool:
        """
        创建（申请）SSL证书

        Args:
            domain: 域名列表
            dns_provider_id: DNS服务商ID
            email: 邮箱
            cert_crypto: 加密算法，默认 RSA
            cert_provider: 证书服务商，默认 letsencrypt
            very_domain: 验证域名（cname 手动验证 / auto 自动验证）
            remark: 备注
            csr: 可选，自定义 CSR（PEM）
            csr_key: 可选，与 CSR 配对的私钥（PEM），与 csr 成对传入
        """
        data = {
            'domain': domain,
            'dnsProviderId': dns_provider_id,
            'email': email,
            'certCrypto': cert_crypto,
            'certProvider': cert_provider,
            'veryDomain': very_domain,
            'remark': remark,
        }
        if csr:
            data['csr'] = csr
        if csr_key:
            data['csrKey'] = csr_key

        result = self._client.post('/api/v1/domain/ssl/certificate', data)
        self._client.ensure_ok(result, '创建SSL证书')
        return True

    def list_certificates(self, page: int = 1, page_size: int = 10, keyword: str = '',
                          status: Optional[str] = None,
                          expiring_days: Optional[int] = None) -> Dict[str, Any]:
        """
        获取SSL证书列表

        Returns:
            Dict: {items, total, page, pageSize, stats, certificates}
        """
        params = {'page': page, 'pageSize': page_size}
        if keyword:
            params['keyword'] = keyword
        if status:
            params['status'] = status
        if expiring_days is not None:
            params['expiringDays'] = expiring_days

        result = self._client.get('/api/v1/domain/ssl/certificates', params)
        self._client.ensure_ok(result, '获取SSL证书列表')

        data = result.get('data') or {}
        items = data.get('items') or []
        data['certificates'] = [SSLCertificate(item) for item in items]
        return data

    def get_certificate(self, certificate_id: int) -> CertificateDetail:
        """获取证书详情"""
        result = self._client.get('/api/v1/domain/ssl/certificate/detail', {'id': certificate_id})
        self._client.ensure_ok(result, '获取证书详情')
        return CertificateDetail(result.get('data') or {})

    def get_challenge(self, domain: str) -> Dict[str, Any]:
        """获取域名证书验证信息"""
        result = self._client.post('/api/v1/domain/ssl/certificate/challenge', {'domain': domain})
        self._client.ensure_ok(result, '获取证书验证信息')
        return result.get('data') or {}

    def verify_dns(self, domain: str, dig: str) -> bool:
        """验证域名证书 DNS 记录"""
        result = self._client.post('/api/v1/domain/ssl/certificate/dnsVerify',
                                   {'domain': domain, 'dig': dig})
        self._client.ensure_ok(result, '验证证书DNS记录')
        return True

    def get_download_url(self, certificate_id: int, web_server: str = 'nginx') -> str:
        """获取证书下载地址（服务端打包后返回 OSS 链接）"""
        result = self._client.get('/api/v1/domain/ssl/certificate/download', {
            'id': certificate_id,
            'webServer': web_server,
        })
        self._client.ensure_ok(result, '获取证书下载地址')
        return result.get('data')

    def download_certificate(self, certificate_id: int, web_server: str = 'nginx') -> bytes:
        """下载证书压缩包，返回文件内容"""
        url = self.get_download_url(certificate_id, web_server)
        if not url:
            raise ValueError('服务端未返回证书下载地址')
        return self._client.download(url)

    def save_certificate(self, certificate_id: int, file_path: str,
                         web_server: str = 'nginx') -> None:
        """下载证书并保存到本地文件"""
        content = self.download_certificate(certificate_id, web_server)
        with open(file_path, 'wb') as f:
            f.write(content)

    def delete_certificate(self, certificate_id: int) -> bool:
        """删除证书"""
        result = self._client.delete('/api/v1/domain/ssl/certificate', {'id': certificate_id})
        self._client.ensure_ok(result, '删除证书')
        return True

    def list_active_certificates(self) -> List[SSLCertificate]:
        """获取未过期的有效证书"""
        result = self._client.get('/api/v1/domain/ssl/active/certificates')
        self._client.ensure_ok(result, '获取活跃证书列表')
        items = result.get('data') or []
        return [SSLCertificate(item) for item in items]

    def list_logs(self, domain: str, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """获取证书操作日志"""
        result = self._client.post(
            '/api/v1/domain/ssl/certificate/logs',
            data={'domain': domain},
            params={'page': page, 'pageSize': page_size},
        )
        self._client.ensure_ok(result, '获取证书日志')

        data = result.get('data') or {}
        items = data.get('items') or []
        data['logs'] = [CertificateLog(item) for item in items]
        return data

    def manual_renew(self, certificate_id: int) -> bool:
        """手动续签证书"""
        result = self._client.post('/api/v1/domain/ssl/certificate/manual-renew',
                                   {'id': certificate_id})
        self._client.ensure_ok(result, '手动续签证书')
        return True

    def get_renew_status(self, certificate_id: int) -> RenewStatus:
        """获取证书续签状态"""
        result = self._client.get('/api/v1/domain/ssl/certificate/renew-status',
                                  {'id': certificate_id})
        self._client.ensure_ok(result, '获取续签状态')
        return RenewStatus(result.get('data') or {})

    def list_deployments(self, certificate_id: int) -> List[DeploymentSummary]:
        """获取证书部署详情"""
        result = self._client.get('/api/v1/domain/ssl/certificate/deployments',
                                  {'id': certificate_id})
        self._client.ensure_ok(result, '获取证书部署详情')
        items = result.get('data') or []
        return [DeploymentSummary(item) for item in items]

    def update_remark(self, certificate_id: int, remark: str) -> bool:
        """更新证书备注"""
        result = self._client.put('/api/v1/domain/ssl/certificate/remark',
                                  {'id': certificate_id, 'remark': remark})
        self._client.ensure_ok(result, '更新证书备注')
        return True

    def import_certificate(self, certificate: str, private_key: str,
                           issuer_certificate: str = "", remark: str = "") -> bool:
        """导入已有 PEM 证书与私钥"""
        data = {
            'certificate': certificate,
            'privateKey': private_key,
        }
        if issuer_certificate:
            data['issuerCertificate'] = issuer_certificate
        if remark:
            data['remark'] = remark
        result = self._client.post('/api/v1/domain/ssl/certificate/import', data)
        self._client.ensure_ok(result, '导入SSL证书')
        return True

    def list_certificate_providers(self) -> List[Dict[str, Any]]:
        """获取可用证书签发厂商列表"""
        result = self._client.get('/api/v1/domain/ssl/certificate/providers')
        self._client.ensure_ok(result, '获取证书签发厂商列表')
        data = result.get('data')
        return data if isinstance(data, list) else []
