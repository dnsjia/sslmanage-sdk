"""
AccessKey 管理模块

对应客户端 `client.access_key`，支持创建、查询、更新、启停、删除以及使用日志查询。
"""

import json
from typing import Dict, List, Any, Optional

from .exceptions import ValidationError


class AccessKey:
    """AccessKey 信息（SecretKey 仅在创建时返回）"""

    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.user_id = data.get('userId')
        self.access_key_id = data.get('accessKeyId')
        self.name = data.get('name')
        self.description = data.get('description')
        self.status = data.get('status')
        self.last_used_at = data.get('lastUsedAt')
        self.expires_at = data.get('expiresAt')
        self.permissions = data.get('permissions')
        self.ip_whitelist = data.get('ipWhitelist')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')

    @property
    def permission_map(self) -> Dict[str, List[str]]:
        """将权限 JSON 字符串解析为 资源 -> 操作列表"""
        if not self.permissions:
            return {'*': ['*']}
        if isinstance(self.permissions, dict):
            return self.permissions
        try:
            parsed = json.loads(self.permissions)
            return parsed if isinstance(parsed, dict) else {}
        except (TypeError, ValueError):
            return {}

    @property
    def ip_list(self) -> List[str]:
        """将逗号分隔的 IP 白名单解析为列表"""
        if not self.ip_whitelist:
            return []
        if isinstance(self.ip_whitelist, list):
            return self.ip_whitelist
        return [item.strip() for item in self.ip_whitelist.split(',') if item.strip()]

    def is_active(self) -> bool:
        """是否启用且未过期（过期时间由服务端判定，此处仅判断状态）"""
        return bool(self.status)

    def __repr__(self):
        return f"<AccessKey {self.name} {self.access_key_id} active={self.is_active()}>"


class CreatedAccessKey(AccessKey):
    """创建 AccessKey 的响应，包含一次性返回的 SecretKey"""

    def __init__(self, data: Dict[str, Any]):
        super().__init__(data)
        self.secret_key = data.get('secretKey')


class AccessKeyUsageLog:
    """AccessKey 使用日志"""

    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.access_key_id = data.get('accessKeyId')
        self.user_id = data.get('userId')
        self.api_path = data.get('apiPath')
        self.method = data.get('method')
        self.client_ip = data.get('clientIp')
        self.user_agent = data.get('userAgent')
        self.status_code = data.get('statusCode')
        self.response_time = data.get('responseTime')
        self.request_body = data.get('requestBody')
        self.response_body = data.get('responseBody')
        self.created_at = data.get('createdAt')

    def __repr__(self):
        return f"<AccessKeyUsageLog {self.method} {self.api_path} {self.status_code}>"


class AccessKeyManager:
    """AccessKey 管理器"""

    def __init__(self, client):
        self._client = client

    @staticmethod
    def _build_permissions(permissions: Optional[Dict[str, List[str]]]) -> Optional[List[Dict[str, Any]]]:
        if not permissions:
            return None
        return [
            {'resource': resource, 'actions': actions}
            for resource, actions in permissions.items()
        ]

    def create_access_key(self, name: str, description: str = '',
                          expires_at: Optional[str] = None,
                          permissions: Optional[Dict[str, List[str]]] = None,
                          ip_whitelist: Optional[List[str]] = None) -> CreatedAccessKey:
        """
        创建 AccessKey

        Args:
            name: 名称（必填）
            description: 描述
            expires_at: 过期时间，格式 `YYYY-MM-DD HH:MM:SS`，为空表示永不过期
            permissions: 权限，格式 {资源: [操作]}，如 {'ssl': ['read', 'create']}；为空表示全部 API
            ip_whitelist: IP 白名单，如 ['192.168.1.1', '10.0.0.0/8']；为空表示不限制

        Returns:
            CreatedAccessKey: 包含一次性返回的 secret_key
        """
        if not name:
            raise ValidationError('name 不能为空')

        data = {
            'name': name,
            'description': description,
            'expiresAt': expires_at,
            'permissions': self._build_permissions(permissions),
            'ipWhitelist': ip_whitelist,
        }
        result = self._client.post('/api/v1/accessKey', data)
        self._client.ensure_ok(result, '创建AccessKey')
        return CreatedAccessKey(result.get('data') or {})

    def list_access_keys(self, page: int = 1, page_size: int = 10,
                         keyword: str = '') -> Dict[str, Any]:
        """获取 AccessKey 列表"""
        params = {'page': page, 'pageSize': page_size}
        if keyword:
            params['keyword'] = keyword

        result = self._client.get('/api/v1/accessKey', params)
        self._client.ensure_ok(result, '获取AccessKey列表')

        data = result.get('data') or {}
        items = data.get('items') or []
        data['access_keys'] = [AccessKey(item) for item in items]
        return data

    def get_access_key(self, access_key_id: str) -> AccessKey:
        """获取 AccessKey 详情"""
        result = self._client.get(f'/api/v1/accessKey/{access_key_id}')
        self._client.ensure_ok(result, '获取AccessKey详情')
        return AccessKey(result.get('data') or {})

    def update_access_key(self, access_key_id: str, name: str,
                          description: str = '',
                          expires_at: Optional[str] = None,
                          permissions: Optional[Dict[str, List[str]]] = None,
                          ip_whitelist: Optional[List[str]] = None,
                          status: Optional[bool] = None) -> AccessKey:
        """
        更新 AccessKey 配置

        Args:
            access_key_id: AccessKey ID
            name: 名称（必填）
            description: 描述
            expires_at: 过期时间，格式 `YYYY-MM-DD HH:MM:SS`，为空表示永不过期
            permissions: 权限，为空表示全部 API
            ip_whitelist: IP 白名单，为空表示不限制
            status: 可选，启用/禁用
        """
        if not name:
            raise ValidationError('name 不能为空')

        data = {
            'name': name,
            'description': description,
            'expiresAt': expires_at,
            'permissions': self._build_permissions(permissions),
            'ipWhitelist': ip_whitelist or [],
        }
        if status is not None:
            data['status'] = status

        result = self._client.put(f'/api/v1/accessKey/{access_key_id}', data)
        self._client.ensure_ok(result, '更新AccessKey')
        return AccessKey(result.get('data') or {})

    def update_access_key_status(self, access_key_id: str, enabled: bool) -> bool:
        """启用或禁用 AccessKey"""
        result = self._client.put(f'/api/v1/accessKey/{access_key_id}/status',
                                  {'status': enabled})
        self._client.ensure_ok(result, '更新AccessKey状态')
        return True

    def delete_access_key(self, access_key_id: str) -> bool:
        """删除 AccessKey"""
        result = self._client.delete(f'/api/v1/accessKey/{access_key_id}')
        self._client.ensure_ok(result, '删除AccessKey')
        return True

    def list_usage_logs(self, access_key_id: Optional[str] = None,
                        page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取使用日志

        Args:
            access_key_id: 指定 AccessKey 时仅返回该密钥日志，为空时返回全部
        """
        params = {'page': page, 'pageSize': page_size}
        path = (f'/api/v1/accessKey/{access_key_id}/logs'
                if access_key_id else '/api/v1/accessKey/logs')

        result = self._client.get(path, params)
        self._client.ensure_ok(result, '获取AccessKey使用日志')

        data = result.get('data') or {}
        items = data.get('items') or []
        data['logs'] = [AccessKeyUsageLog(item) for item in items]
        return data
