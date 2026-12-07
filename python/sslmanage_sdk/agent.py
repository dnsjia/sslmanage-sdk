"""
Agent管理模块
"""

from typing import Dict, List, Any, Optional
from .exceptions import SSLManageException


class Agent:
    """Agent信息"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self.os_type = data.get('osType')
        self.remark = data.get('remark')
        self.token = data.get('token')
        self.status = data.get('status')
        self.hostname = data.get('hostname')
        self.ip = data.get('ip')
        self.version = data.get('version')
        self.os_name = data.get('osName')
        self.arch = data.get('arch')
        self.last_heartbeat = data.get('lastHeartbeat')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class AgentManager:
    """Agent管理器"""
    
    def __init__(self, client):
        self._client = client
    
    def create_agent(self, name: str, os_type: str, remark: str = "") -> Dict[str, Any]:
        """
        创建Agent
        
        Args:
            name: Agent名称
            os_type: 操作系统类型 (linux, windows, darwin等)
            remark: 备注
            
        Returns:
            Dict: 创建结果，包含安装脚本
        """
        data = {
            'name': name,
            'osType': os_type,
            'remark': remark
        }
        
        result = self._client.post('/api/v1/agent', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"创建Agent失败: {result.get('errMsg')}")
        
        return result['data']
    
    def list_agents(self, page: int = 1, page_size: int = 10, keyword: str = "") -> Dict[str, Any]:
        """
        获取Agent列表
        
        Args:
            page: 页码
            page_size: 每页数量
            keyword: 搜索关键词
            
        Returns:
            Dict: 包含Agent列表和分页信息
        """
        params = {
            'page': page,
            'pageSize': page_size,
            'keyword': keyword
        }
        
        result = self._client.get('/api/v1/agent', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取Agent列表失败: {result.get('errMsg')}")
        
        # 转换Agent列表
        data = result['data']
        if 'items' in data:
            data['agents'] = [Agent(agent) for agent in data['items']]
        
        return data
    
    def update_agent(self, agent_id: int, name: str = None, remark: str = None) -> bool:
        """
        更新Agent
        
        Args:
            agent_id: Agent ID
            name: Agent名称 (可选)
            remark: 备注 (可选)
            
        Returns:
            bool: 更新是否成功
        """
        data = {'id': agent_id}
        
        if name is not None:
            data['name'] = name
        if remark is not None:
            data['remark'] = remark
        
        result = self._client.put('/api/v1/agent', data)
        
        return result.get('errCode') == 0
    
    def delete_agent(self, agent_id: int) -> bool:
        """
        删除Agent
        
        Args:
            agent_id: Agent ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': agent_id}
        
        result = self._client.delete('/api/v1/agent', data)
        
        return result.get('errCode') == 0

    def discover_sites(self, agent_id: int) -> List[Dict[str, Any]]:
        """发现 Agent 宿主机上的 Web 站点"""
        result = self._client.get(f'/api/v1/agent/{agent_id}/sites')
        if result.get('errCode') != 0:
            raise SSLManageException(f"发现宿主机站点失败: {result.get('errMsg')}")
        data = result.get('data')
        return data if isinstance(data, list) else []

    def discover_iis_bindings(self, agent_id: int) -> List[Dict[str, Any]]:
        """发现 Windows Agent 上的 IIS HTTPS/SNI 绑定"""
        result = self._client.get(f'/api/v1/agent/{agent_id}/iis-bindings')
        if result.get('errCode') != 0:
            raise SSLManageException(f"发现IIS绑定失败: {result.get('errMsg')}")
        data = result.get('data')
        return data if isinstance(data, list) else []

    def discover_k8s_secrets(self, agent_id: int, namespace: str = "",
                             credential_id: Optional[int] = None) -> Dict[str, Any]:
        """发现 Agent 可访问的 Kubernetes TLS Secret"""
        params: Dict[str, Any] = {}
        if namespace:
            params['namespace'] = namespace
        if credential_id is not None and credential_id > 0:
            params['credentialId'] = credential_id

        result = self._client.get(f'/api/v1/agent/{agent_id}/k8s-secrets', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"发现K8s Secret失败: {result.get('errMsg')}")
        return result.get('data') or {}

    def get_k8s_manifest(self, agent_id: int, namespace: str = "",
                         namespaces: Optional[List[str]] = None,
                         cluster_role: Optional[bool] = None,
                         image: str = "", server_domain: str = "") -> Dict[str, Any]:
        """获取 Kubernetes Agent 部署清单与 apply 命令"""
        params: Dict[str, Any] = {'id': agent_id}
        if namespace:
            params['namespace'] = namespace
        if namespaces:
            params['namespaces'] = ','.join(namespaces)
        if cluster_role is not None:
            params['clusterRole'] = cluster_role
        if image:
            params['image'] = image
        if server_domain:
            params['serverDomain'] = server_domain

        result = self._client.get('/api/v1/agent/k8s-manifest', params)
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取K8s部署清单失败: {result.get('errMsg')}")
        return result.get('data') or {}