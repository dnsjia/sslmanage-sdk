"""
SSL证书管理API端点

实现SSL证书的创建、查询、更新、删除等功能。
"""

from typing import Optional, List, Dict, Any
from sslmanage.exceptions import ValidationError
from sslmanage.utils.validators import InputValidator
from sslmanage.api.base import PaginatedAPI


class CertificateAPI(PaginatedAPI):
    """SSL证书管理API端点类"""

    def create_certificate(self, 
                          domain: str,
                          cert_type: str = "DV",
                          validity_days: int = 90,
                          **kwargs) -> Dict[str, Any]:
        """
        创建SSL证书

        Args:
            domain: 域名
            cert_type: 证书类型（DV/OV/EV）
            validity_days: 有效期天数
            **kwargs: 其他证书参数

        Returns:
            Dict[str, Any]: 证书创建结果

        Raises:
            ValidationError: 参数验证失败
            AuthenticationError: 认证失败
            APIException: API调用失败
        """
        # 参数验证
        if not domain or not isinstance(domain, str):
            raise ValidationError("域名不能为空")
        
        domain = domain.strip().lower()
        if not InputValidator.validate_domain(domain):
            raise ValidationError("域名格式不正确")

        if cert_type not in ["DV", "OV", "EV"]:
            raise ValidationError("证书类型必须是DV、OV或EV")

        if not isinstance(validity_days, int) or validity_days <= 0:
            raise ValidationError("有效期天数必须是正整数")

        payload = {
            "domain": domain,
            "cert_type": cert_type,
            "validity_days": validity_days,
            **kwargs
        }

        return self.post("/certificates", json=payload)

    def get_certificate(self, cert_id: str) -> Dict[str, Any]:
        """
        获取单个SSL证书信息

        Args:
            cert_id: 证书ID

        Returns:
            Dict[str, Any]: 证书详细信息
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        return self.get(f"/certificates/{cert_id}")

    def list_certificates(self, 
                         domain: Optional[str] = None,
                         status: Optional[str] = None,
                         page: int = 1,
                         page_size: int = 20) -> Dict[str, Any]:
        """
        获取SSL证书列表

        Args:
            domain: 可选的域名过滤
            status: 可选的状态过滤（active/expired/revoked）
            page: 页码
            page_size: 每页大小

        Returns:
            Dict[str, Any]: 证书列表
        """
        params = {}
        if domain:
            params["domain"] = domain
        if status:
            params["status"] = status

        return self.get_paginated("/certificates", page, page_size, params=params)

    def update_certificate(self, 
                          cert_id: str,
                          **update_data) -> Dict[str, Any]:
        """
        更新SSL证书信息

        Args:
            cert_id: 证书ID
            **update_data: 要更新的数据

        Returns:
            Dict[str, Any]: 更新结果
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        return self.put(f"/certificates/{cert_id}", json=update_data)

    def delete_certificate(self, cert_id: str) -> Dict[str, Any]:
        """
        删除SSL证书

        Args:
            cert_id: 证书ID

        Returns:
            Dict[str, Any]: 删除结果
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        return self.delete(f"/certificates/{cert_id}")

    def renew_certificate(self, cert_id: str) -> Dict[str, Any]:
        """
        续期SSL证书

        Args:
            cert_id: 证书ID

        Returns:
            Dict[str, Any]: 续期结果
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        return self.post(f"/certificates/{cert_id}/renew")

    def download_certificate(self, 
                            cert_id: str,
                            format_type: str = "pem") -> bytes:
        """
        下载SSL证书文件

        Args:
            cert_id: 证书ID
            format_type: 证书格式（pem/der/p12等）

        Returns:
            bytes: 证书文件内容
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        if format_type not in ["pem", "der", "p12", "jks"]:
            raise ValidationError("不支持的证书格式")

        # 使用原始响应方法获取二进制数据
        response = self.get_raw(
            f"/certificates/{cert_id}/download",
            params={"format": format_type}
        )
        return response.content

    def verify_certificate(self, cert_id: str) -> Dict[str, Any]:
        """
        验证SSL证书状态

        Args:
            cert_id: 证书ID

        Returns:
            Dict[str, Any]: 验证结果
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        return self.post(f"/certificates/{cert_id}/verify")

    def get_certificate_logs(self, 
                           cert_id: str,
                           log_type: Optional[str] = None,
                           page: int = 1,
                           page_size: int = 50) -> Dict[str, Any]:
        """
        获取证书操作日志

        Args:
            cert_id: 证书ID
            log_type: 日志类型过滤
            page: 页码
            page_size: 每页大小

        Returns:
            Dict[str, Any]: 日志列表
        """
        if not cert_id:
            raise ValidationError("证书ID不能为空")

        params = {}
        if log_type:
            params["log_type"] = log_type

        return self.get_paginated(
            f"/certificates/{cert_id}/logs",
            page,
            page_size,
            params=params
        )

    def bulk_operations(self, 
                       operation: str,
                       cert_ids: List[str],
                       **operation_params) -> Dict[str, Any]:
        """
        批量操作SSL证书

        Args:
            operation: 操作类型（renew/delete/verify等）
            cert_ids: 证书ID列表
            **operation_params: 操作参数

        Returns:
            Dict[str, Any]: 批量操作结果
        """
        if not operation:
            raise ValidationError("操作类型不能为空")

        if not cert_ids or not isinstance(cert_ids, list):
            raise ValidationError("证书ID列表不能为空")

        if len(cert_ids) > 100:  # 限制批量操作数量
            raise ValidationError("单次批量操作最多支持100个证书")

        payload = {
            "operation": operation,
            "cert_ids": cert_ids,
            **operation_params
        }

        return self.post("/certificates/bulk", json=payload)

    def search_certificates(self, 
                          query: str,
                          search_fields: Optional[List[str]] = None,
                          page: int = 1,
                          page_size: int = 20) -> Dict[str, Any]:
        """
        搜索SSL证书

        Args:
            query: 搜索关键词
            search_fields: 搜索字段列表（domain/organization/serial_number等）
            page: 页码
            page_size: 每页大小

        Returns:
            Dict[str, Any]: 搜索结果
        """
        if not query or not query.strip():
            raise ValidationError("搜索关键词不能为空")

        params = {
            "q": query.strip()
        }
        
        if search_fields:
            params["fields"] = ",".join(search_fields)

        return self.get_paginated("/certificates/search", page, page_size, params=params)

    def get_certificate_statistics(self, 
                                 date_range: Optional[str] = None) -> Dict[str, Any]:
        """
        获取证书统计信息

        Args:
            date_range: 日期范围（7d/30d/90d/1y等）

        Returns:
            Dict[str, Any]: 统计信息
        """
        params = {}
        if date_range:
            params["range"] = date_range

        return self.get("/certificates/statistics", params=params)

    # 使用请求上下文的示例
    def get_certificate_with_custom_headers(self, 
                                          cert_id: str,
                                          custom_headers: Dict[str, str]) -> Dict[str, Any]:
        """
        使用自定义请求头获取证书信息（演示用途）

        Args:
            cert_id: 证书ID
            custom_headers: 自定义请求头

        Returns:
            Dict[str, Any]: 证书信息
        """
        # 使用请求上下文临时添加自定义请求头
        with self.create_request_context(headers=custom_headers):
            return self.get_certificate(cert_id)