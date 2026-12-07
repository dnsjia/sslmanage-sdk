"""
联系人管理模块
"""

from typing import Dict, List, Any, Optional
from .exceptions import SSLManageException


class Contact:
    """联系人信息"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self.email = data.get('email')
        self.phone = data.get('phone')
        self.webhook_url = data.get('webhookUrl')
        self.is_verified = data.get('isVerified')
        self.contact_group = data.get('contactGroup', [])
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')


class ContactGroup:
    """联系人组信息"""
    
    def __init__(self, data: Dict[str, Any]):
        self.id = data.get('id')
        self.name = data.get('name')
        self.describe = data.get('describe')
        self.created_at = data.get('createdAt')
        self.updated_at = data.get('updatedAt')
        
        # 解析联系人列表
        contacts_data = data.get('contacts', [])
        self.contacts = []
        for contact_data in contacts_data:
            contact = Contact(contact_data)
            self.contacts.append(contact)


class ContactManager:
    """联系人管理器"""
    
    def __init__(self, client):
        self._client = client
    
    # ========== 联系人管理 ==========
    
    def create_contact(self, name: str, email: str = "", phone: str = "", 
                      webhook_url: str = "") -> Contact:
        """
        创建联系人
        
        Args:
            name: 联系人姓名
            email: 邮箱地址
            phone: 电话号码
            webhook_url: Webhook URL
            
        Returns:
            Contact: 创建的联系人信息
        """
        data = {
            'name': name,
            'email': email,
            'phone': phone,
            'webhookUrl': webhook_url
        }
        
        result = self._client.post('/api/v1/contact', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"创建联系人失败: {result.get('errMsg')}")
        
        # 服务端创建接口不返回实体，回查列表以补齐 ID
        try:
            contacts = self.list_contacts(page=1, page_size=1000)['contacts']
        except SSLManageException:
            return Contact(data)
        matches = [c for c in contacts
                   if c.name == name and c.email == email and c.phone == phone]
        if matches:
            return max(matches, key=lambda c: c.id or 0)
        return Contact(data)
    
    def list_contacts(self, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        获取联系人列表

        服务端返回全量数组且忽略分页参数，这里按 page/page_size 在客户端分页。

        Args:
            page: 页码
            page_size: 每页数量

        Returns:
            Dict: 包含联系人列表和分页信息
        """
        page = max(int(page), 1)
        page_size = max(int(page_size), 1)
        result = self._client.get('/api/v1/contact', {'page': page, 'pageSize': page_size})
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取联系人列表失败: {result.get('errMsg')}")

        raw = result.get('data') or []
        # 兼容服务端直接返回数组与返回分页对象两种形态
        if isinstance(raw, dict):
            raw = raw.get('items') or []

        start = (page - 1) * page_size
        contacts = [Contact(item) for item in raw[start:start + page_size]]
        return {
            'contacts': contacts,
            'items': raw[start:start + page_size],
            'total': len(raw),
            'page': page,
            'pageSize': page_size,
        }
    
    def update_contact(self, contact_id: int, email: str = None, phone: str = None, 
                      webhook_url: str = None) -> bool:
        """
        更新联系人
        
        Args:
            contact_id: 联系人ID
            email: 邮箱地址 (可选)
            phone: 电话号码 (可选)
            webhook_url: Webhook URL (可选)
            
        Returns:
            bool: 更新是否成功
        """
        data = {'id': contact_id}
        
        if email is not None:
            data['email'] = email
        if phone is not None:
            data['phone'] = phone
        if webhook_url is not None:
            data['webhookUrl'] = webhook_url
        
        result = self._client.put('/api/v1/contact', data)
        
        return result.get('errCode') == 0
    
    def delete_contact(self, contact_id: int) -> bool:
        """
        删除联系人
        
        Args:
            contact_id: 联系人ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': contact_id}
        
        result = self._client.delete('/api/v1/contact', data)
        
        return result.get('errCode') == 0
    
    # ========== 联系人组管理 ==========
    
    def create_contact_group(self, name: str, contact_ids: List[int], describe: str = "") -> ContactGroup:
        """
        创建联系人组
        
        Args:
            name: 联系人组名称
            contact_ids: 联系人ID列表
            describe: 描述
            
        Returns:
            ContactGroup: 创建的联系人组信息
        """
        data = {
            'name': name,
            'contactIds': contact_ids,
            'describe': describe
        }
        
        result = self._client.post('/api/v1/contact/group', data)
        if result.get('errCode') != 0:
            raise SSLManageException(f"创建联系人组失败: {result.get('errMsg')}")

        # 服务端创建接口不返回实体，回查列表以补齐 ID
        try:
            groups = self.list_contact_groups()
        except SSLManageException:
            return ContactGroup(data)
        matches = [g for g in groups if g.name == name and g.describe == describe]
        if matches:
            return max(matches, key=lambda g: g.id or 0)
        return ContactGroup(data)
    
    def list_contact_groups(self) -> List[ContactGroup]:
        """
        获取联系人组列表
        
        Returns:
            List[ContactGroup]: 联系人组列表
        """
        result = self._client.get('/api/v1/contact/groups')
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取联系人组列表失败: {result.get('errMsg')}")
        
        groups = []
        if isinstance(result['data'], list):
            groups = [ContactGroup(group) for group in result['data']]
        
        return groups
    
    def get_contact_group(self, group_id: int) -> ContactGroup:
        """
        获取联系人组详情
        
        Args:
            group_id: 联系人组ID
            
        Returns:
            ContactGroup: 联系人组详情
        """
        result = self._client.get(f'/api/v1/contact/group/{group_id}')
        if result.get('errCode') != 0:
            raise SSLManageException(f"获取联系人组详情失败: {result.get('errMsg')}")
        
        return ContactGroup(result['data'])
    
    def update_contact_group(self, group_id: int, contact_ids: List[int], describe: str = None) -> bool:
        """
        更新联系人组
        
        Args:
            group_id: 联系人组ID
            contact_ids: 联系人ID列表
            describe: 描述 (可选)
            
        Returns:
            bool: 更新是否成功
        """
        data = {
            'id': group_id,
            'contactIds': contact_ids
        }
        
        if describe is not None:
            data['describe'] = describe
        
        result = self._client.put('/api/v1/contact/group', data)
        
        return result.get('errCode') == 0
    
    def delete_contact_group(self, group_id: int) -> bool:
        """
        删除联系人组
        
        Args:
            group_id: 联系人组ID
            
        Returns:
            bool: 删除是否成功
        """
        data = {'id': group_id}
        
        result = self._client.delete('/api/v1/contact/group', data)
        
        return result.get('errCode') == 0