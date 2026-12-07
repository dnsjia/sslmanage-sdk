"""
监控管理模块
"""

from typing import Dict, List, Any, Optional
from .exceptions import SSLManageException


class DomainMonitor:
    """域名监控"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.domain = data.get('domain')
        self.contacts = data.get('contacts', [])
        self.port = data.get('port')
        self.alert_methods = data.get('alertMethods', [])
        self.alert_content = data.get('alertContent', [])
        self.enable_monitor = data.get('enableMonitor')
        self.remark = data.get('remark')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class Alert:
    """告警信息"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.domain = data.get('domain')
        self.alert_type = data.get('alertType')
        self.level = data.get('level')  # info, warning, error, critical
        self.title = data.get('title')
        self.message = data.get('message')
        self.details = data.get('details', {})
        self.status = data.get('status')  # new, sent, resolved
        self.created_at = data.get('createdAt')
        self.resolved_at = data.get('resolvedAt')


class MonitorManager:
    """监控管理器"""
    
    def __init__(self, client):
        self._client = client
    
    def create_domain_monitor(self, domain: str, contacts: List[int], port: int,
                             alert_methods: List[str], alert_content: List[str],
                             enable_monitor: bool, remark: str = "") -> bool:
        """
        创建域名监控
        
        Args:
            domain: 域名
            contacts: 联系人ID列表
            port: 端口号
            alert_methods: 告警方式列表 (如: ['email', 'webhook'])
            alert_content: 告警内容列表 (如: ['ssl_expire', 'ssl_invalid'])
            enable_monitor: 是否启用监控
            remark: 备注
            
        Returns:
            bool: 创建是否成功
        """
        data = {
            'domain': domain,
            'contacts': contacts,
            'port': port,
            'alertMethods': alert_methods,
            'alertContent': alert_content,
            'enableMonitor': enable_monitor,
            'remark': remark
        }
        
        result = self._client.post('/api/v1/monitor/domain', data)
        
        return result.get('errCode') == 0
    
    def list_domain_monitors(self, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取域名监控列表
        
        Args:
            page: 页码
            page_size: 每页数量
            
        Returns:
            Dict: 包含监控列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size
        }
        
        result = self._client.get('/api/v1/monitor/domains', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取域名监控列表失败: {result.get('errMsg')}")
        
        # 转换监控列表
        data = result['data']
        if 'items' in data:
            data['monitors'] = [DomainMonitor(monitor) for monitor in data['items']]
        
        return data
    
    def update_domain_monitor(self, monitor_id: int, domain: str = None, 
                             contacts: List[int] = None, port: int = None,
                             alert_methods: List[str] = None, 
                             alert_content: List[str] = None,
                             enable_monitor: bool = None, remark: str = None) -> bool:
        """
        更新域名监控
        
        Args:
            monitor_id: 监控ID
            domain: 域名 (可选)
            contacts: 联系人ID列表 (可选)
            port: 端口号 (可选)
            alert_methods: 告警方式列表 (可选)
            alert_content: 告警内容列表 (可选)
            enable_monitor: 是否启用监控 (可选)
            remark: 备注 (可选)
            
        Returns:
            bool: 更新是否成功
        """
        data = {'id': monitor_id}
        
        if domain is not None:
            data['domain'] = domain
        if contacts is not None:
            data['contacts'] = contacts
        if port is not None:
            data['port'] = port
        if alert_methods is not None:
            data['alertMethods'] = alert_methods
        if alert_content is not None:
            data['alertContent'] = alert_content
        if enable_monitor is not None:
            data['enableMonitor'] = enable_monitor
        if remark is not None:
            data['remark'] = remark
        
        result = self._client.put('/api/v1/monitor/domain', data)
        
        return result.get('errCode') == 0
    
    def update_domain_monitor_status(self, monitor_id: int, enable_monitor: bool) -> bool:
        """
        更新域名监控状态（启用/禁用）
        
        Args:
            monitor_id: 监控ID
            enable_monitor: 是否启用监控
            
        Returns:
            bool: 更新是否成功
        """
        data = {
            'id': monitor_id,
            'enableMonitor': enable_monitor
        }
        
        result = self._client.put('/api/v1/monitor/domain/status', data)
        
        return result.get('errCode') == 0
    
    def delete_domain_monitor(self, monitor_id: int) -> bool:
        """
        删除域名监控
        
        Args:
            monitor_id: 监控ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': monitor_id}
        
        result = self._client.delete('/api/v1/monitor/domain', data)
        
        return result.get('errCode') == 0
    
    def list_alerts(self, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取告警列表
        
        Args:
            page: 页码
            page_size: 每页数量
            
        Returns:
            Dict: 包含告警列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size
        }
        
        result = self._client.get('/api/v1/monitor/domain/alerts', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取告警列表失败: {result.get('errMsg')}")
        
        # 转换告警列表
        data = result['data']
        if 'items' in data:
            data['alerts'] = [Alert(alert) for alert in data['items']]
        
        return data