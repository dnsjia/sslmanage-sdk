package sslmanage

import (
	"fmt"
	"net/url"
	"strconv"
	"strings"
)

// Agent Agent信息
type Agent struct {
	ID            int    `json:"id"`
	Name          string `json:"name"`
	OSType        string `json:"osType"`
	Remark        string `json:"remark"`
	Token         string `json:"token"`
	Status        string `json:"status"`
	Hostname      string `json:"hostname"`
	IP            string `json:"ip"`
	Version       string `json:"version"`
	OSName        string `json:"osName"`
	Arch          string `json:"arch"`
	LastHeartbeat string `json:"lastHeartbeat"`
	CreatedAt     string `json:"createdAt"`
	UpdatedAt     string `json:"updatedAt"`
}

// CreateAgentRequest 创建Agent请求
type CreateAgentRequest struct {
	Name   string `json:"name"`
	OSType string `json:"osType"`
	Remark string `json:"remark"`
}

// CreateAgentResponse 创建Agent响应
type CreateAgentResponse struct {
	InstallScript string `json:"installScript"`
}

// UpdateAgentRequest 更新Agent请求
type UpdateAgentRequest struct {
	ID     int    `json:"id"`
	Name   string `json:"name"`
	Remark string `json:"remark"`
}

// DeleteAgentRequest 删除Agent请求
type DeleteAgentRequest struct {
	ID int `json:"id"`
}

// AgentListResponse Agent列表响应
type AgentListResponse struct {
	Items    []Agent `json:"items"`
	Total    int64   `json:"total"`
	Page     int     `json:"page"`
	PageSize int     `json:"pageSize"`
}

// CreateAgent 创建Agent
func (c *Client) CreateAgent(req *CreateAgentRequest) (*CreateAgentResponse, error) {
	var result struct {
		Response
		Data CreateAgentResponse `json:"data"`
	}

	err := c.Post("/api/v1/agent", req, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("create agent failed: %s", result.ErrMsg)
	}

	return &result.Data, nil
}

// ListAgents 获取Agent列表
func (c *Client) ListAgents(page, pageSize int, keyword string) (*AgentListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
		"keyword":  {keyword},
	}

	var result struct {
		Response
		Data AgentListResponse `json:"data"`
	}

	err := c.Get("/api/v1/agent", params, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("list agents failed: %s", result.ErrMsg)
	}

	return &result.Data, nil
}

// UpdateAgent 更新Agent
func (c *Client) UpdateAgent(req *UpdateAgentRequest) error {
	var result Response
	err := c.Put("/api/v1/agent", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("update agent failed: %s", result.ErrMsg)
	}

	return nil
}

// DeleteAgent 删除Agent
func (c *Client) DeleteAgent(agentID int) error {
	req := &DeleteAgentRequest{ID: agentID}

	var result Response
	err := c.Delete("/api/v1/agent", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("delete agent failed: %s", result.ErrMsg)
	}

	return nil
}

// HostInstance 宿主机站点发现实例（Nginx/Apache/Caddy/IIS 等）
type HostInstance struct {
	InstanceID        string        `json:"instanceId"`
	WebServer         string        `json:"webServer"`
	BinaryPath        string        `json:"binaryPath,omitempty"`
	ConfigPath        string        `json:"configPath,omitempty"`
	WorkingDir        string        `json:"workingDir,omitempty"`
	ServiceName       string        `json:"serviceName,omitempty"`
	Locatable         bool          `json:"locatable"`
	UnlocatableReason string        `json:"unlocatableReason,omitempty"`
	Sites             []VirtualSite `json:"sites"`
}

// VirtualSite 宿主机虚拟站点信息
type VirtualSite struct {
	SiteName              string   `json:"siteName"`
	Domains               []string `json:"domains"`
	ListenPorts           []int    `json:"listenPorts,omitempty"`
	HasHTTPS              bool     `json:"hasHttps"`
	CertPath              string   `json:"certPath,omitempty"`
	PrivateKeyPath        string   `json:"privateKeyPath,omitempty"`
	CertChainPath         string   `json:"certChainPath,omitempty"`
	IISBindingInformation string   `json:"iisBindingInformation,omitempty"`
	IISExpectedThumbprint string   `json:"iisExpectedThumbprint,omitempty"`
	Parseable             bool     `json:"parseable"`
	UnparseableReason     string   `json:"unparseableReason,omitempty"`
	SharedWithSites       []string `json:"sharedWithSites,omitempty"`
	SharedSiteDomains     []string `json:"sharedSiteDomains,omitempty"`
}

// IISBinding Windows IIS HTTPS/SNI 绑定信息
type IISBinding struct {
	SiteName           string `json:"siteName"`
	BindingInformation string `json:"bindingInformation"`
	Thumbprint         string `json:"thumbprint"`
}

// K8sSecretSummary Kubernetes TLS Secret 摘要
type K8sSecretSummary struct {
	Namespace       string   `json:"namespace"`
	Name            string   `json:"name"`
	Hosts           []string `json:"hosts,omitempty"`
	ResourceVersion string   `json:"resourceVersion,omitempty"`
	ManagedBy       string   `json:"managedBy,omitempty"`
	Immutable       bool     `json:"immutable,omitempty"`
	CanManage       bool     `json:"canManage"`
	BlockedReason   string   `json:"blockedReason,omitempty"`
}

// K8sDiscoveryResult Kubernetes TLS Secret 发现结果
type K8sDiscoveryResult struct {
	Action       string             `json:"action"`
	TaskID       string             `json:"taskId"`
	Failed       bool               `json:"failed,omitempty"`
	ErrorCode    string             `json:"errorCode,omitempty"`
	ErrorMessage string             `json:"errorMessage,omitempty"`
	Namespaces   []string           `json:"namespaces,omitempty"`
	Secrets      []K8sSecretSummary `json:"secrets,omitempty"`
}

// GetK8sManifestRequest 获取 Kubernetes Agent 部署清单请求
type GetK8sManifestRequest struct {
	AgentID      int
	Namespace    string
	Namespaces   []string
	ClusterRole  *bool
	Image        string
	ServerDomain string
}

// GetK8sManifestResponse Kubernetes Agent 部署清单响应
type GetK8sManifestResponse struct {
	Manifest     string   `json:"manifest"`
	ApplyCommand string   `json:"applyCommand"`
	Namespace    string   `json:"namespace"`
	Namespaces   []string `json:"namespaces"`
	ClusterRole  bool     `json:"clusterRole"`
}

// DiscoverAgentSites 发现 Agent 宿主机上的 Web 站点
func (c *Client) DiscoverAgentSites(agentID int) ([]HostInstance, error) {
	var result struct {
		Response
		Data []HostInstance `json:"data"`
	}
	if err := c.Get(fmt.Sprintf("/api/v1/agent/%d/sites", agentID), nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// DiscoverAgentIISBindings 发现 Windows Agent 上的 IIS HTTPS/SNI 绑定
func (c *Client) DiscoverAgentIISBindings(agentID int) ([]IISBinding, error) {
	var result struct {
		Response
		Data []IISBinding `json:"data"`
	}
	if err := c.Get(fmt.Sprintf("/api/v1/agent/%d/iis-bindings", agentID), nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return result.Data, nil
}

// DiscoverAgentK8sSecrets 发现 Agent 可访问的 Kubernetes TLS Secret
func (c *Client) DiscoverAgentK8sSecrets(agentID int, namespace string, credentialID int) (*K8sDiscoveryResult, error) {
	params := url.Values{}
	if namespace != "" {
		params.Set("namespace", namespace)
	}
	if credentialID > 0 {
		params.Set("credentialId", strconv.Itoa(credentialID))
	}

	var result struct {
		Response
		Data K8sDiscoveryResult `json:"data"`
	}
	if err := c.Get(fmt.Sprintf("/api/v1/agent/%d/k8s-secrets", agentID), params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// GetAgentK8sManifest 获取 Kubernetes Agent 部署清单与 apply 命令
func (c *Client) GetAgentK8sManifest(req *GetK8sManifestRequest) (*GetK8sManifestResponse, error) {
	params := url.Values{
		"id": {strconv.Itoa(req.AgentID)},
	}
	if req.Namespace != "" {
		params.Set("namespace", req.Namespace)
	}
	if len(req.Namespaces) > 0 {
		params.Set("namespaces", strings.Join(req.Namespaces, ","))
	}
	if req.ClusterRole != nil {
		params.Set("clusterRole", strconv.FormatBool(*req.ClusterRole))
	}
	if req.Image != "" {
		params.Set("image", req.Image)
	}
	if req.ServerDomain != "" {
		params.Set("serverDomain", req.ServerDomain)
	}

	var result struct {
		Response
		Data GetK8sManifestResponse `json:"data"`
	}
	if err := c.Get("/api/v1/agent/k8s-manifest", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}
