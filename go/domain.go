package sslmanage

import (
	"fmt"
	"net/url"
	"strconv"
)

// 支持的 DNS-01 服务商常量（与服务端 SupportedDNSProviders 一致，共 20 家）
const (
	DNSProviderAliyun       = "aliyun"
	DNSProviderTencent      = "tencent"
	DNSProviderHuawei       = "huawei"
	DNSProviderVolcano      = "volcano"
	DNSProviderAWS          = "aws"
	DNSProviderAzure        = "azure"
	DNSProviderGCP          = "gcp"
	DNSProviderOracle       = "oracle"
	DNSProviderClouDNS      = "cloudns"
	DNSProviderCloudflare   = "cloudflare"
	DNSProviderDeSEC        = "desec"
	DNSProviderGoDaddy      = "godaddy"
	DNSProviderGname        = "gname"
	DNSProviderGandi        = "gandi"
	DNSProviderDigitalOcean = "digitalocean"
	DNSProviderLinode       = "linode"
	DNSProviderNamecom      = "namecom"
	DNSProviderBaidu        = "baidu"
	DNSProviderCTYun        = "ctyun"
	DNSProviderDNSLA        = "dnsla"
)

// SupportedDNSProviders 服务端支持的全部 20 家 DNS 服务商标识列表
var SupportedDNSProviders = []string{
	DNSProviderAliyun,
	DNSProviderTencent,
	DNSProviderHuawei,
	DNSProviderVolcano,
	DNSProviderAWS,
	DNSProviderAzure,
	DNSProviderGCP,
	DNSProviderOracle,
	DNSProviderClouDNS,
	DNSProviderCloudflare,
	DNSProviderDeSEC,
	DNSProviderGoDaddy,
	DNSProviderGname,
	DNSProviderGandi,
	DNSProviderDigitalOcean,
	DNSProviderLinode,
	DNSProviderNamecom,
	DNSProviderBaidu,
	DNSProviderCTYun,
	DNSProviderDNSLA,
}

// CertProviderOption 可用证书签发厂商
type CertProviderOption struct {
	Key  string `json:"key"`
	Name string `json:"name"`
}

// ImportSSLCertificateRequest 导入已有 PEM 证书请求
type ImportSSLCertificateRequest struct {
	Certificate       string `json:"certificate"`
	PrivateKey        string `json:"privateKey"`
	IssuerCertificate string `json:"issuerCertificate,omitempty"`
	Remark            string `json:"remark,omitempty"`
}

// DomainProvider 域名提供商
type DomainProvider struct {
	ID        int    `json:"id"`
	Name      string `json:"name"`
	Provider  string `json:"provider"`
	AccessKey string `json:"accessKey,omitempty"`
	SecretKey string `json:"secretKey,omitempty"`
	CreatedAt string `json:"createdAt"`
	UpdatedAt string `json:"updatedAt"`
}

// SSLCertificate SSL证书（字段与服务端 ssl_certificate 表一致）
type SSLCertificate struct {
	ID            int    `json:"id"`
	CertificateId string `json:"certificateId"`
	Domain        string `json:"domain"`
	Status        string `json:"status"`
	ExpiredAt     string `json:"expiredAt"`
	CertCrypto    string `json:"certCrypto"`
	CertProvider  string `json:"certProvider"`
	DomainType    string `json:"domainType"`
	CertType      string `json:"certType"`
	DnsProviderId int    `json:"dnsProviderId"`
	VeryDomain    string `json:"veryDomain"`
	Email         string `json:"email"`
	Remark        string `json:"remark"`
	CreatedAt     string `json:"createdAt"`
	UpdatedAt     string `json:"updatedAt"`
}

// SSLCertificateLog 证书操作日志
type SSLCertificateLog struct {
	ID            int    `json:"id"`
	CertificateId string `json:"certificateId"`
	Domain        string `json:"domain"`
	Action        string `json:"action"`
	Status        string `json:"status"`
	Message       string `json:"message"`
	CreatedAt     string `json:"createdAt"`
	UpdatedAt     string `json:"updatedAt"`
}

// CertificateStats 证书统计
type CertificateStats struct {
	Success  int64 `json:"success"`
	Expiring int64 `json:"expiring"`
	Expired  int64 `json:"expired"`
	Pending  int64 `json:"pending"`
	Waiting  int64 `json:"waiting"`
	Failed   int64 `json:"failed"`
	Total    int64 `json:"total"`
}

// CertificateDetail 证书详情
type CertificateDetail struct {
	ID                int    `json:"id"`
	CertificateId     string `json:"certificateId"`
	Domain            string `json:"domain"`
	Status            string `json:"status"`
	CertProvider      string `json:"certProvider"`
	CertCrypto        string `json:"certCrypto"`
	DomainType        string `json:"domainType"`
	CertType          string `json:"certType"`
	Email             string `json:"email"`
	Remark            string `json:"remark"`
	ExpiredAt         string `json:"expiredAt"`
	DaysUntilExpiry   int    `json:"daysUntilExpiry"`
	CreatedAt         string `json:"createdAt"`
	UpdatedAt         string `json:"updatedAt"`
	PrivateKey        string `json:"privateKey,omitempty"`
	Certificate       string `json:"certificate,omitempty"`
	IssuerCertificate string `json:"issuerCertificate,omitempty"`
	DeploymentCount   int    `json:"deploymentCount"`
}

// RenewStatus 续签状态
type RenewStatus struct {
	CanRenew         bool   `json:"canRenew"`
	Reason           string `json:"reason"`
	DaysUntilExpiry  int    `json:"daysUntilExpiry"`
	TodayFailedCount int    `json:"todayFailedCount"`
	MaxRetryPerDay   int    `json:"maxRetryPerDay"`
	Status           string `json:"status"`
}

// DeploymentSummary 证书部署摘要
type DeploymentSummary struct {
	TaskId     string `json:"taskId"`
	Product    string `json:"product"`
	Provider   string `json:"provider"`
	TaskName   string `json:"taskName"`
	ResourceId string `json:"resourceId"`
	Region     string `json:"region"`
	Status     string `json:"status"`
	LastUpdate string `json:"lastUpdate"`
}

// CreateDomainProviderRequest 创建域名提供商请求
type CreateDomainProviderRequest struct {
	Name      string `json:"name"`
	Provider  string `json:"provider"`
	AccessKey string `json:"accessKey"`
	SecretKey string `json:"secretKey"`
}

// CreateSSLCertificateRequest 创建SSL证书请求
type CreateSSLCertificateRequest struct {
	Domain        []string `json:"domain"`
	DnsProviderID int      `json:"dnsProviderId"`
	Email         string   `json:"email"`
	CertCrypto    string   `json:"certCrypto,omitempty"`
	CertProvider  string   `json:"certProvider,omitempty"`
	VeryDomain    string   `json:"veryDomain,omitempty"`
	Remark        string   `json:"remark,omitempty"`
	Csr           string   `json:"csr,omitempty"`
	CsrKey        string   `json:"csrKey,omitempty"`
}

// BatchDeleteRequest 批量删除请求
type BatchDeleteRequest struct {
	IDs []int `json:"ids"`
}

// DeleteSSLCertificateRequest 删除SSL证书请求
type DeleteSSLCertificateRequest struct {
	ID int `json:"id"`
}

// GetDomainCertificateChallengeRequest 获取域名证书验证请求
type GetDomainCertificateChallengeRequest struct {
	Domain string `json:"domain"`
}

// VerifyDomainCertificateDNSRequest 验证域名证书DNS请求
type VerifyDomainCertificateDNSRequest struct {
	Domain string `json:"domain"`
	Dig    string `json:"dig"`
}

// CertificateLogRequest 证书日志查询请求
type CertificateLogRequest struct {
	Domain string `json:"domain"`
}

// CertificateLogListResponse 证书日志列表响应
type CertificateLogListResponse struct {
	Items    []SSLCertificateLog `json:"items"`
	Total    int64               `json:"total"`
	Page     int                 `json:"page"`
	PageSize int                 `json:"pageSize"`
}

// UpdateCertificateRemarkRequest 更新证书备注请求
type UpdateCertificateRemarkRequest struct {
	ID     int    `json:"id"`
	Remark string `json:"remark"`
}

// DomainProviderListResponse 域名提供商列表响应
type DomainProviderListResponse struct {
	Items    []DomainProvider `json:"items"`
	Total    int64            `json:"total"`
	Page     int              `json:"page"`
	PageSize int              `json:"pageSize"`
}

// SSLCertificateListResponse SSL证书列表响应
type SSLCertificateListResponse struct {
	Items    []SSLCertificate `json:"items"`
	Total    int64            `json:"total"`
	Page     int              `json:"page"`
	PageSize int              `json:"pageSize"`
	Stats    CertificateStats `json:"stats"`
}

// CreateDomainProvider 创建域名提供商
func (c *Client) CreateDomainProvider(req *CreateDomainProviderRequest) error {
	var result Response
	if err := c.Post("/api/v1/domain/provider", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// ListDomainProviders 获取域名提供商列表
func (c *Client) ListDomainProviders(page, pageSize int, keyword string) (*DomainProviderListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}
	if keyword != "" {
		params.Set("keyword", keyword)
	}

	var result struct {
		Response
		Data DomainProviderListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/domain/providers", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// UpdateDomainProvider 更新域名提供商
func (c *Client) UpdateDomainProvider(id int, req *CreateDomainProviderRequest) error {
	var result Response
	if err := c.Put(fmt.Sprintf("/api/v1/domain/provider/%d", id), req, &result); err != nil {
		return err
	}
	return result.Err()
}

// DeleteDomainProviders 删除域名提供商（批量）
func (c *Client) DeleteDomainProviders(ids []int) error {
	var result Response
	if err := c.Delete("/api/v1/domain/provider", &BatchDeleteRequest{IDs: ids}, &result); err != nil {
		return err
	}
	return result.Err()
}

// CreateSSLCertificate 创建SSL证书
func (c *Client) CreateSSLCertificate(req *CreateSSLCertificateRequest) error {
	if req.CertCrypto == "" {
		req.CertCrypto = "RSA"
	}
	if req.CertProvider == "" {
		req.CertProvider = "letsencrypt"
	}

	var result Response
	if err := c.Post("/api/v1/domain/ssl/certificate", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// ListSSLCertificates 获取SSL证书列表
func (c *Client) ListSSLCertificates(page, pageSize int, keyword string) (*SSLCertificateListResponse, error) {
	return c.ListSSLCertificatesWithFilter(page, pageSize, keyword, "", 0)
}

// ListSSLCertificatesWithFilter 按可选状态与即将过期天数过滤获取SSL证书列表
func (c *Client) ListSSLCertificatesWithFilter(page, pageSize int, keyword, status string, expiringDays int) (*SSLCertificateListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}
	if keyword != "" {
		params.Set("keyword", keyword)
	}
	if status != "" {
		params.Set("status", status)
	}
	if expiringDays > 0 {
		params.Set("expiringDays", strconv.Itoa(expiringDays))
	}

	var result struct {
		Response
		Data SSLCertificateListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificates", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// ImportSSLCertificate 导入已有 PEM 证书与私钥
func (c *Client) ImportSSLCertificate(req *ImportSSLCertificateRequest) error {
	var result Response
	if err := c.Post("/api/v1/domain/ssl/certificate/import", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// GetCertificateProviders 获取可用证书签发厂商列表
func (c *Client) GetCertificateProviders() ([]CertProviderOption, error) {
	var result struct {
		Response
		Data []CertProviderOption `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificate/providers", nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// GetSSLCertificate 获取证书详情
func (c *Client) GetSSLCertificate(certificateID int) (*CertificateDetail, error) {
	params := url.Values{"id": {strconv.Itoa(certificateID)}}

	var result struct {
		Response
		Data CertificateDetail `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificate/detail", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// GetSSLCertificateChallenge 获取SSL证书验证信息
func (c *Client) GetSSLCertificateChallenge(domain string) (map[string]interface{}, error) {
	var result struct {
		Response
		Data map[string]interface{} `json:"data"`
	}
	if err := c.Post("/api/v1/domain/ssl/certificate/challenge", &GetDomainCertificateChallengeRequest{Domain: domain}, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// VerifySSLCertificateDNS 验证SSL证书DNS记录
func (c *Client) VerifySSLCertificateDNS(domain, dig string) error {
	var result Response
	if err := c.Post("/api/v1/domain/ssl/certificate/dnsVerify", &VerifyDomainCertificateDNSRequest{Domain: domain, Dig: dig}, &result); err != nil {
		return err
	}
	return result.Err()
}

// GetSSLCertificateDownloadURL 获取证书下载地址
// webServer 取值：nginx、apache、iis、tomcat；服务端打包后返回 OSS 下载链接
func (c *Client) GetSSLCertificateDownloadURL(certificateID int, webServer string) (string, error) {
	params := url.Values{
		"id":        {strconv.Itoa(certificateID)},
		"webServer": {webServer},
	}

	var result struct {
		Response
		Data string `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificate/download", params, &result); err != nil {
		return "", err
	}
	if err := result.Err(); err != nil {
		return "", err
	}
	return result.Data, nil
}

// DeleteSSLCertificate 删除SSL证书
func (c *Client) DeleteSSLCertificate(certificateID int) error {
	var result Response
	if err := c.Delete("/api/v1/domain/ssl/certificate", &DeleteSSLCertificateRequest{ID: certificateID}, &result); err != nil {
		return err
	}
	return result.Err()
}

// ListActiveSSLCertificates 获取活跃的SSL证书列表
func (c *Client) ListActiveSSLCertificates() ([]SSLCertificate, error) {
	var result struct {
		Response
		Data []SSLCertificate `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/active/certificates", nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// GetSSLCertificateLogs 获取证书操作日志
func (c *Client) GetSSLCertificateLogs(domain string, page, pageSize int) (*CertificateLogListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data CertificateLogListResponse `json:"data"`
	}
	if err := c.PostWithParams("/api/v1/domain/ssl/certificate/logs", params, &CertificateLogRequest{Domain: domain}, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// ManualRenewSSLCertificate 手动续签证书
func (c *Client) ManualRenewSSLCertificate(certificateID int) error {
	var result Response
	if err := c.Post("/api/v1/domain/ssl/certificate/manual-renew", map[string]int{"id": certificateID}, &result); err != nil {
		return err
	}
	return result.Err()
}

// GetSSLCertificateRenewStatus 获取证书续签状态
func (c *Client) GetSSLCertificateRenewStatus(certificateID int) (*RenewStatus, error) {
	params := url.Values{"id": {strconv.Itoa(certificateID)}}

	var result struct {
		Response
		Data RenewStatus `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificate/renew-status", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// GetSSLCertificateDeployments 获取证书部署详情
func (c *Client) GetSSLCertificateDeployments(certificateID int) ([]DeploymentSummary, error) {
	params := url.Values{"id": {strconv.Itoa(certificateID)}}

	var result struct {
		Response
		Data []DeploymentSummary `json:"data"`
	}
	if err := c.Get("/api/v1/domain/ssl/certificate/deployments", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// UpdateCertificateRemark 更新证书备注
func (c *Client) UpdateCertificateRemark(certificateID int, remark string) error {
	var result Response
	req := &UpdateCertificateRemarkRequest{ID: certificateID, Remark: remark}
	if err := c.Put("/api/v1/domain/ssl/certificate/remark", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// RetryDeployNotification 重新发送已签发证书的自动部署通知
func (c *Client) RetryDeployNotification(certificateID int) error {
	var result Response
	if err := c.Post("/api/v1/domain/ssl/certificate/deployment-notification/retry", map[string]int{"id": certificateID}, &result); err != nil {
		return err
	}
	return result.Err()
}
