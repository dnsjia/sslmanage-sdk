package sslmanage

import (
	"encoding/json"
	"fmt"
	"net/url"
	"strconv"
)

// VMDeployTask 虚拟机部署任务
type VMDeployTask struct {
	ID                     int         `json:"id"`
	TaskId                 string      `json:"taskId,omitempty"`
	TaskName               string      `json:"taskName"`
	DomainID               int         `json:"domainId"`
	WebServer              string      `json:"webServer,omitempty"`
	BinaryPath             string      `json:"binaryPath,omitempty"`
	ConfigPath             string      `json:"configPath,omitempty"`
	WorkingDir             string      `json:"workingDir,omitempty"`
	ServiceName            string      `json:"serviceName,omitempty"`
	EnableInitialHTTPS     bool        `json:"enableInitialHttps,omitempty"`
	InitialHTTPPort        int         `json:"initialHttpPort,omitempty"`
	InitialHTTPSPort       int         `json:"initialHttpsPort,omitempty"`
	ConfirmedSharedSites   interface{} `json:"confirmedSharedSites,omitempty"`
	SharedSiteDomains      []string    `json:"sharedSiteDomains,omitempty"`
	IISSiteName            string      `json:"iisSiteName,omitempty"`
	IISBindingInformation  string      `json:"iisBindingInformation,omitempty"`
	IISExpectedThumbprint  string      `json:"iisExpectedThumbprint,omitempty"`
	K8sNamespace           string      `json:"k8sNamespace,omitempty"`
	K8sSecretName          string      `json:"k8sSecretName,omitempty"`
	K8sSNI                 string      `json:"k8sSni,omitempty"`
	K8sCredentialId        int         `json:"k8sCredentialId,omitempty"`
	K8sExpectedFingerprint string      `json:"k8sExpectedFingerprint,omitempty"`
	PrivateKeyPath         string      `json:"privateKeyPath"`
	CertPath               string      `json:"certPath"`
	CertChainPath          string      `json:"certChainPath"`
	Command                string      `json:"command"`
	AgentID                int         `json:"agentId"`
	Status                 string      `json:"status"`
	CreatedAt              string      `json:"createdAt"`
	UpdatedAt              string      `json:"updatedAt"`
}

// CreateVMDeployTaskRequest 创建虚拟机部署任务请求
type CreateVMDeployTaskRequest struct {
	DomainID               int      `json:"domainId"`
	TaskName               string   `json:"taskName"`
	WebServer              string   `json:"webServer,omitempty"`
	BinaryPath             string   `json:"binaryPath,omitempty"`
	ConfigPath             string   `json:"configPath,omitempty"`
	WorkingDir             string   `json:"workingDir,omitempty"`
	ServiceName            string   `json:"serviceName,omitempty"`
	EnableInitialHTTPS     bool     `json:"enableInitialHttps,omitempty"`
	InitialHTTPPort        int      `json:"initialHttpPort,omitempty"`
	InitialHTTPSPort       int      `json:"initialHttpsPort,omitempty"`
	ConfirmedSharedSites   []string `json:"confirmedSharedSites,omitempty"`
	SharedSiteDomains      []string `json:"sharedSiteDomains,omitempty"`
	IISSiteName            string   `json:"iisSiteName,omitempty"`
	IISBindingInformation  string   `json:"iisBindingInformation,omitempty"`
	IISExpectedThumbprint  string   `json:"iisExpectedThumbprint,omitempty"`
	K8sNamespace           string   `json:"k8sNamespace,omitempty"`
	K8sSecretName          string   `json:"k8sSecretName,omitempty"`
	K8sSNI                 string   `json:"k8sSni,omitempty"`
	K8sCredentialId        int      `json:"k8sCredentialId,omitempty"`
	K8sExpectedFingerprint string   `json:"k8sExpectedFingerprint,omitempty"`
	PrivateKeyPath         string   `json:"privateKeyPath,omitempty"`
	CertPath               string   `json:"certPath,omitempty"`
	CertChainPath          string   `json:"certChainPath,omitempty"`
	Command                string   `json:"command,omitempty"`
	AgentID                int      `json:"agentId"`
}

// UpdateVMDeployTaskRequest 更新虚拟机部署任务请求
type UpdateVMDeployTaskRequest struct {
	TaskName               string   `json:"taskName,omitempty"`
	WebServer              string   `json:"webServer,omitempty"`
	BinaryPath             string   `json:"binaryPath,omitempty"`
	ConfigPath             string   `json:"configPath,omitempty"`
	WorkingDir             string   `json:"workingDir,omitempty"`
	ServiceName            string   `json:"serviceName,omitempty"`
	EnableInitialHTTPS     bool     `json:"enableInitialHttps,omitempty"`
	InitialHTTPPort        int      `json:"initialHttpPort,omitempty"`
	InitialHTTPSPort       int      `json:"initialHttpsPort,omitempty"`
	ConfirmedSharedSites   []string `json:"confirmedSharedSites,omitempty"`
	SharedSiteDomains      []string `json:"sharedSiteDomains,omitempty"`
	IISSiteName            string   `json:"iisSiteName,omitempty"`
	IISBindingInformation  string   `json:"iisBindingInformation,omitempty"`
	IISExpectedThumbprint  string   `json:"iisExpectedThumbprint,omitempty"`
	K8sNamespace           string   `json:"k8sNamespace,omitempty"`
	K8sSecretName          string   `json:"k8sSecretName,omitempty"`
	K8sSNI                 string   `json:"k8sSni,omitempty"`
	K8sCredentialId        int      `json:"k8sCredentialId,omitempty"`
	K8sExpectedFingerprint string   `json:"k8sExpectedFingerprint,omitempty"`
	PrivateKeyPath         string   `json:"privateKeyPath,omitempty"`
	CertPath               string   `json:"certPath,omitempty"`
	CertChainPath          string   `json:"certChainPath,omitempty"`
	Command                string   `json:"command,omitempty"`
}

// VMDeployTaskListResponse 虚拟机部署任务列表响应
type VMDeployTaskListResponse struct {
	Items    []VMDeployTask `json:"items"`
	Total    int64          `json:"total"`
	Page     int            `json:"page"`
	PageSize int            `json:"pageSize"`
}

// CreateVMDeployTask 创建虚拟机部署任务
func (c *Client) CreateVMDeployTask(req *CreateVMDeployTaskRequest) error {
	var result Response
	if err := c.Post("/api/v1/deploy/vm", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// ListVMDeployTasks 获取虚拟机部署任务列表
func (c *Client) ListVMDeployTasks(page, pageSize int) (*VMDeployTaskListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data VMDeployTaskListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/deploy/vm", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// UpdateVMDeployTask 更新虚拟机部署任务（支持 *UpdateVMDeployTaskRequest 或 map[string]interface{}）
func (c *Client) UpdateVMDeployTask(taskID int, req interface{}) error {
	var result Response
	if err := c.Put(fmt.Sprintf("/api/v1/deploy/vm/%d", taskID), req, &result); err != nil {
		return err
	}
	return result.Err()
}

// DeleteVMDeployTask 删除虚拟机部署任务
func (c *Client) DeleteVMDeployTask(taskID int) error {
	req := map[string]interface{}{"id": taskID}

	var result Response
	if err := c.Delete("/api/v1/deploy/vm", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// ========== 多云凭证与统一云产品部署 ==========

// MultiCloudProvider 多云凭证信息
type MultiCloudProvider struct {
	ID        int    `json:"id"`
	Name      string `json:"name"`
	Provider  string `json:"provider"`
	AccessKey string `json:"accessKey,omitempty"`
	SecretKey string `json:"secretKey,omitempty"`
	Disabled  *bool  `json:"disabled,omitempty"`
	CreatedAt string `json:"createdAt"`
	UpdatedAt string `json:"updatedAt"`
}

// CreateMultiCloudProviderRequest 创建/更新多云凭证请求
type CreateMultiCloudProviderRequest struct {
	Name      string `json:"name"`
	Provider  string `json:"provider"`
	AccessKey string `json:"accessKey"`
	SecretKey string `json:"secretKey"`
}

// MultiCloudProviderListResponse 多云凭证列表响应
type MultiCloudProviderListResponse struct {
	Items    []MultiCloudProvider `json:"items"`
	Total    int64                `json:"total"`
	Page     int                  `json:"page"`
	PageSize int                  `json:"pageSize"`
}

// CloudRegion 云厂商地域
type CloudRegion struct {
	Provider       string `json:"provider"`
	RegionID       string `json:"regionId"`
	RegionEndpoint string `json:"regionEndpoint"`
	LocalName      string `json:"localName"`
}

// MultiCloudResourceRequest 查询云资源请求
type MultiCloudResourceRequest struct {
	Provider       string `json:"provider"`
	Product        string `json:"product"`
	SecretID       int    `json:"secretId"`
	RegionID       string `json:"regionId"`
	VaultName      string `json:"vaultName,omitempty"`
	SubAppID       string `json:"subAppId,omitempty"`
	ProxyID        string `json:"proxyId,omitempty"`
	InstanceID     string `json:"instanceId,omitempty"`
	AcceleratorID  string `json:"acceleratorId,omitempty"`
	Domain         string `json:"domain,omitempty"`
	LoadBalancerID string `json:"loadBalancerId,omitempty"`
	ListenerID     string `json:"listenerId,omitempty"`
	Namespace      string `json:"namespace,omitempty"`
}

// CreateCloudDeployTaskRequest 创建/更新统一云产品部署任务请求
type CreateCloudDeployTaskRequest struct {
	CertID       int    `json:"certId"`
	Product      string `json:"product"`
	Provider     string `json:"provider"`
	RegionID     string `json:"regionId"`
	TaskName     string `json:"taskName"`
	SecretID     int    `json:"secretId"`
	ResourceID   string `json:"resourceId"`
	ResourceName string `json:"resourceName,omitempty"`
	ListenerID   string `json:"listenerId,omitempty"`
	ListenerPort int32  `json:"listenerPort,omitempty"`
	ExtDomain    string `json:"extDomain,omitempty"`
}

// CreateDeployTaskResult 创建云产品部署任务响应
type CreateDeployTaskResult struct {
	Product string `json:"product"`
	TaskID  string `json:"taskId"`
	Status  string `json:"status"`
}

// CloudDeployTask 统一云产品部署任务
type CloudDeployTask struct {
	ID           int    `json:"id"`
	TaskID       string `json:"taskId"`
	TaskName     string `json:"taskName"`
	Product      string `json:"product"`
	Provider     string `json:"provider"`
	SecretID     int    `json:"secretId"`
	RegionID     string `json:"regionId"`
	CertID       int    `json:"certId"`
	Domain       string `json:"domain"`
	ResourceID   string `json:"resourceId"`
	ResourceName string `json:"resourceName"`
	ListenerID   string `json:"listenerId"`
	ListenerPort int32  `json:"listenerPort"`
	ExtDomain    string `json:"extDomain"`
	LastCertID   string `json:"lastCertId"`
	Status       string `json:"status"`
	Enabled      *bool  `json:"enabled"`
	RetryCount   int    `json:"retryCount"`
	FailedReason string `json:"failedReason,omitempty"`
	CreatedAt    string `json:"createdAt"`
	UpdatedAt    string `json:"updatedAt"`
}

// CloudDeployTaskListResponse 统一云产品部署任务列表响应
type CloudDeployTaskListResponse struct {
	Items    []CloudDeployTask `json:"items"`
	Total    int64             `json:"total"`
	Page     int               `json:"page"`
	PageSize int               `json:"pageSize"`
}

// DeployEvent 部署事件
type DeployEvent struct {
	EventID      string          `json:"eventId"`
	TaskID       string          `json:"taskId"`
	StrategyType string          `json:"strategyType"`
	Type         string          `json:"type"`
	Message      string          `json:"message"`
	ErrorCode    string          `json:"errorCode"`
	Stage        string          `json:"stage"`
	Timestamp    string          `json:"timestamp"`
	Metadata     json.RawMessage `json:"metadata,omitempty"`
}

// RetryDeployTaskResponse 重试部署任务响应
type RetryDeployTaskResponse struct {
	TaskID     string `json:"taskId"`
	RetryCount int    `json:"retryCount"`
	Status     string `json:"status"`
}

// ListMultiCloudProviders 获取多云凭证列表
func (c *Client) ListMultiCloudProviders(page, pageSize int, keyword string) (*MultiCloudProviderListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}
	if keyword != "" {
		params.Set("keyword", keyword)
	}

	var result struct {
		Response
		Data MultiCloudProviderListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/deploy/multi/cloud", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// CreateMultiCloudProvider 创建多云凭证
func (c *Client) CreateMultiCloudProvider(req *CreateMultiCloudProviderRequest) error {
	var result Response
	if err := c.Post("/api/v1/deploy/multi/cloud", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// UpdateMultiCloudProvider 更新多云凭证
func (c *Client) UpdateMultiCloudProvider(id int, req *CreateMultiCloudProviderRequest) error {
	var result Response
	if err := c.Put(fmt.Sprintf("/api/v1/deploy/multi/cloud/%d", id), req, &result); err != nil {
		return err
	}
	return result.Err()
}

// DeleteMultiCloudProvider 批量删除多云凭证
func (c *Client) DeleteMultiCloudProvider(ids []int) error {
	var result Response
	if err := c.Delete("/api/v1/deploy/multi/cloud", &BatchDeleteRequest{IDs: ids}, &result); err != nil {
		return err
	}
	return result.Err()
}

// ListCloudRegions 查询云厂商地域列表
func (c *Client) ListCloudRegions(provider, product string) ([]CloudRegion, error) {
	req := map[string]string{
		"provider": provider,
		"product":  product,
	}
	var result struct {
		Response
		Data []CloudRegion `json:"data"`
	}
	if err := c.Post("/api/v1/deploy/multi/cloud/regions", req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// GetMultiCloudResource 查询云资源列表（负载均衡/存储桶/域名等）
func (c *Client) GetMultiCloudResource(req *MultiCloudResourceRequest) (interface{}, error) {
	var result struct {
		Response
		Data interface{} `json:"data"`
	}
	if err := c.Post("/api/v1/deploy/multi/cloud/resource", req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// CreateCloudDeployTask 创建统一云产品部署任务
func (c *Client) CreateCloudDeployTask(req *CreateCloudDeployTaskRequest) (*CreateDeployTaskResult, error) {
	var result struct {
		Response
		Data CreateDeployTaskResult `json:"data"`
	}
	if err := c.Post("/api/v1/deploy/multi/cloud/task", req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// ListCloudDeployTasks 分页查询统一云产品部署任务
func (c *Client) ListCloudDeployTasks(page, pageSize int, keyword, product, provider, status string) (*CloudDeployTaskListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}
	if keyword != "" {
		params.Set("keyword", keyword)
	}
	if product != "" {
		params.Set("product", product)
	}
	if provider != "" {
		params.Set("provider", provider)
	}
	if status != "" {
		params.Set("status", status)
	}

	var result struct {
		Response
		Data CloudDeployTaskListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/deploy/multi/cloud/tasks", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// UpdateCloudDeployTask 更新统一云产品部署任务
func (c *Client) UpdateCloudDeployTask(taskID string, req *CreateCloudDeployTaskRequest) error {
	var result Response
	if err := c.Put(fmt.Sprintf("/api/v1/deploy/multi/cloud/task/%s", url.PathEscape(taskID)), req, &result); err != nil {
		return err
	}
	return result.Err()
}

// UpdateCloudTaskStatus 启用或暂停云产品部署任务
func (c *Client) UpdateCloudTaskStatus(taskID, product string, enabled bool) error {
	req := map[string]interface{}{
		"taskId":  taskID,
		"enabled": enabled,
		"product": product,
	}
	var result Response
	if err := c.Put("/api/v1/deploy/multi/cloud/task/status", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// UpdateCloudTaskName 修改云产品部署任务名称
func (c *Client) UpdateCloudTaskName(taskID, taskName, product string) error {
	req := map[string]string{
		"taskId":   taskID,
		"taskName": taskName,
		"product":  product,
	}
	var result Response
	if err := c.Put("/api/v1/deploy/multi/cloud/task/name", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// DeleteCloudTasks 删除云产品部署任务
func (c *Client) DeleteCloudTasks(taskID, product string) error {
	req := map[string]string{
		"taskId":  taskID,
		"product": product,
	}
	var result Response
	if err := c.Delete("/api/v1/deploy/multi/cloud/task", req, &result); err != nil {
		return err
	}
	return result.Err()
}

// GetDeployEvents 获取部署任务的事件列表
func (c *Client) GetDeployEvents(taskID string) ([]DeployEvent, error) {
	var result struct {
		Response
		Data []DeployEvent `json:"data"`
	}
	if err := c.Get(fmt.Sprintf("/api/v1/deploy/events/%s", url.PathEscape(taskID)), nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// RetryDeployTask 重试部署任务（云产品或 VM）
func (c *Client) RetryDeployTask(taskID, product string) (*RetryDeployTaskResponse, error) {
	req := map[string]string{
		"taskId":  taskID,
		"product": product,
	}
	var result struct {
		Response
		Data RetryDeployTaskResponse `json:"data"`
	}
	if err := c.Post("/api/v1/deploy/retry", req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}
