package sslmanage

import (
	"encoding/json"
	"fmt"
	"net/url"
	"strconv"
	"strings"
)

// AccessKeyPermission 权限配置
type AccessKeyPermission struct {
	Resource string   `json:"resource"`
	Actions  []string `json:"actions"`
}

// AccessKey AccessKey信息（SecretKey 仅在创建时返回）
type AccessKey struct {
	ID          int    `json:"id"`
	UserID      string `json:"userId"`
	AccessKeyID string `json:"accessKeyId"`
	Name        string `json:"name"`
	Description string `json:"description"`
	Status      *bool  `json:"status"`
	LastUsedAt  string `json:"lastUsedAt"`
	ExpiresAt   string `json:"expiresAt"`
	Permissions string `json:"permissions"`
	IPWhitelist string `json:"ipWhitelist"`
	CreatedAt   string `json:"createdAt"`
	UpdatedAt   string `json:"updatedAt"`
}

// PermissionMap 将存储的权限 JSON 字符串解析为资源->操作列表
func (a *AccessKey) PermissionMap() map[string][]string {
	if strings.TrimSpace(a.Permissions) == "" {
		return map[string][]string{"*": {"*"}}
	}
	var perms map[string][]string
	if err := json.Unmarshal([]byte(a.Permissions), &perms); err != nil {
		return nil
	}
	return perms
}

// IPList 将逗号分隔的 IP 白名单解析为切片
func (a *AccessKey) IPList() []string {
	if strings.TrimSpace(a.IPWhitelist) == "" {
		return nil
	}
	parts := strings.Split(a.IPWhitelist, ",")
	out := make([]string, 0, len(parts))
	for _, p := range parts {
		if p = strings.TrimSpace(p); p != "" {
			out = append(out, p)
		}
	}
	return out
}

// AccessKeyWithSecret 创建 AccessKey 时的响应，包含一次性返回的 SecretKey
type AccessKeyWithSecret struct {
	AccessKey
	SecretKey string `json:"secretKey"`
}

// CreateAccessKeyRequest 创建 AccessKey 请求
type CreateAccessKeyRequest struct {
	Name        string                `json:"name"`
	Description string                `json:"description,omitempty"`
	ExpiresAt   *string               `json:"expiresAt,omitempty"` // 格式：2006-01-02 15:04:05，为空表示永不过期
	Permissions []AccessKeyPermission `json:"permissions,omitempty"`
	IPWhitelist []string              `json:"ipWhitelist,omitempty"`
}

// UpdateAccessKeyRequest 更新 AccessKey 请求
type UpdateAccessKeyRequest struct {
	Name        string                `json:"name"`
	Description string                `json:"description,omitempty"`
	ExpiresAt   *string               `json:"expiresAt"` // 为空表示永不过期
	Permissions []AccessKeyPermission `json:"permissions,omitempty"`
	IPWhitelist []string              `json:"ipWhitelist"`
	Status      *bool                 `json:"status,omitempty"`
}

// AccessKeyUsageLog AccessKey 使用日志
type AccessKeyUsageLog struct {
	ID           int    `json:"id"`
	AccessKeyID  string `json:"accessKeyId"`
	UserID       string `json:"userId"`
	APIPath      string `json:"apiPath"`
	Method       string `json:"method"`
	ClientIP     string `json:"clientIp"`
	UserAgent    string `json:"userAgent"`
	StatusCode   int    `json:"statusCode"`
	ResponseTime int64  `json:"responseTime"`
	RequestBody  string `json:"requestBody"`
	ResponseBody string `json:"responseBody"`
	CreatedAt    string `json:"createdAt"`
}

// AccessKeyListResponse AccessKey 列表响应
type AccessKeyListResponse struct {
	Items    []AccessKey `json:"items"`
	Total    int64       `json:"total"`
	Page     int         `json:"page"`
	PageSize int         `json:"pageSize"`
}

// AccessKeyUsageLogListResponse 使用日志列表响应
type AccessKeyUsageLogListResponse struct {
	Items    []AccessKeyUsageLog `json:"items"`
	Total    int64               `json:"total"`
	Page     int                 `json:"page"`
	PageSize int                 `json:"pageSize"`
}

// CreateAccessKey 创建 AccessKey（SecretKey 仅在此次响应中返回）
func (c *Client) CreateAccessKey(req *CreateAccessKeyRequest) (*AccessKeyWithSecret, error) {
	var result struct {
		Response
		Data AccessKeyWithSecret `json:"data"`
	}
	if err := c.Post("/api/v1/accessKey", req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// ListAccessKeys 获取 AccessKey 列表
func (c *Client) ListAccessKeys(page, pageSize int, keyword string) (*AccessKeyListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}
	if keyword != "" {
		params.Set("keyword", keyword)
	}

	var result struct {
		Response
		Data AccessKeyListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/accessKey", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// GetAccessKey 获取 AccessKey 详情
func (c *Client) GetAccessKey(accessKeyID string) (*AccessKey, error) {
	var result struct {
		Response
		Data AccessKey `json:"data"`
	}
	if err := c.Get("/api/v1/accessKey/"+url.PathEscape(accessKeyID), nil, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// UpdateAccessKey 更新 AccessKey 配置
func (c *Client) UpdateAccessKey(accessKeyID string, req *UpdateAccessKeyRequest) (*AccessKey, error) {
	var result struct {
		Response
		Data AccessKey `json:"data"`
	}
	if err := c.Put("/api/v1/accessKey/"+url.PathEscape(accessKeyID), req, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// UpdateAccessKeyStatus 启用或禁用 AccessKey
func (c *Client) UpdateAccessKeyStatus(accessKeyID string, enabled bool) error {
	var result Response
	body := map[string]bool{"status": enabled}
	if err := c.Put(fmt.Sprintf("/api/v1/accessKey/%s/status", url.PathEscape(accessKeyID)), body, &result); err != nil {
		return err
	}
	return result.Err()
}

// DeleteAccessKey 删除 AccessKey
func (c *Client) DeleteAccessKey(accessKeyID string) error {
	var result Response
	if err := c.Delete("/api/v1/accessKey/"+url.PathEscape(accessKeyID), nil, &result); err != nil {
		return err
	}
	return result.Err()
}

// GetAccessKeyLogs 获取指定 AccessKey 的使用日志
func (c *Client) GetAccessKeyLogs(accessKeyID string, page, pageSize int) (*AccessKeyUsageLogListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data AccessKeyUsageLogListResponse `json:"data"`
	}
	if err := c.Get(fmt.Sprintf("/api/v1/accessKey/%s/logs", url.PathEscape(accessKeyID)), params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}

// GetUserAccessKeyLogs 获取当前用户全部 AccessKey 的使用日志
func (c *Client) GetUserAccessKeyLogs(page, pageSize int) (*AccessKeyUsageLogListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data AccessKeyUsageLogListResponse `json:"data"`
	}
	if err := c.Get("/api/v1/accessKey/logs", params, &result); err != nil {
		return nil, err
	}
	if err := result.Err(); err != nil {
		return nil, err
	}
	return &result.Data, nil
}
