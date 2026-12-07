package sslmanage

import (
	"fmt"
	"net/url"
	"strconv"
)

// DomainMonitor 域名监控
type DomainMonitor struct {
	ID            int      `json:"id"`
	Domain        string   `json:"domain"`
	Contacts      []int    `json:"contacts"`
	Port          int      `json:"port"`
	AlertMethods  []string `json:"alertMethods"`
	AlertContent  []string `json:"alertContent"`
	EnableMonitor bool     `json:"enableMonitor"`
	Remark        string   `json:"remark"`
	CreatedAt     string   `json:"createdAt"`
	UpdatedAt     string   `json:"updatedAt"`
}

// Alert 告警信息
type Alert struct {
	ID         int                    `json:"id"`
	Domain     string                 `json:"domain"`
	AlertType  string                 `json:"alertType"`
	Level      string                 `json:"level"`
	Title      string                 `json:"title"`
	Message    string                 `json:"message"`
	Details    map[string]interface{} `json:"details"`
	Status     string                 `json:"status"`
	CreatedAt  string                 `json:"createdAt"`
	ResolvedAt string                 `json:"resolvedAt"`
}

// CreateDomainMonitorRequest 创建域名监控请求
type CreateDomainMonitorRequest struct {
	Domain        string   `json:"domain"`
	Contacts      []int    `json:"contacts"`
	Port          int      `json:"port"`
	AlertMethods  []string `json:"alertMethods"`
	AlertContent  []string `json:"alertContent"`
	EnableMonitor bool     `json:"enableMonitor"`
	Remark        string   `json:"remark"`
}

// UpdateDomainMonitorRequest 更新域名监控请求
type UpdateDomainMonitorRequest struct {
	ID            int      `json:"id"`
	Domain        string   `json:"domain"`
	Contacts      []int    `json:"contacts"`
	Port          int      `json:"port"`
	AlertMethods  []string `json:"alertMethods"`
	AlertContent  []string `json:"alertContent"`
	EnableMonitor bool     `json:"enableMonitor"`
	Remark        string   `json:"remark"`
}

// UpdateDomainMonitorStatusRequest 更新域名监控状态请求
type UpdateDomainMonitorStatusRequest struct {
	ID            int  `json:"id"`
	EnableMonitor bool `json:"enableMonitor"`
}

// DeleteDomainMonitorRequest 删除域名监控请求
type DeleteDomainMonitorRequest struct {
	ID int `json:"id"`
}

// DomainMonitorListResponse 域名监控列表响应
type DomainMonitorListResponse struct {
	Items    []DomainMonitor `json:"items"`
	Total    int64           `json:"total"`
	Page     int             `json:"page"`
	PageSize int             `json:"pageSize"`
}

// AlertListResponse 告警列表响应
type AlertListResponse struct {
	Items    []Alert `json:"items"`
	Total    int64   `json:"total"`
	Page     int     `json:"page"`
	PageSize int     `json:"pageSize"`
}

// CreateDomainMonitor 创建域名监控
func (c *Client) CreateDomainMonitor(req *CreateDomainMonitorRequest) error {
	var result Response
	err := c.Post("/api/v1/monitor/domain", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("create domain monitor failed: %s", result.ErrMsg)
	}

	return nil
}

// ListDomainMonitors 获取域名监控列表
func (c *Client) ListDomainMonitors(page, pageSize int) (*DomainMonitorListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data DomainMonitorListResponse `json:"data"`
	}

	err := c.Get("/api/v1/monitor/domains", params, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("list domain monitors failed: %s", result.ErrMsg)
	}

	return &result.Data, nil
}

// UpdateDomainMonitor 更新域名监控
func (c *Client) UpdateDomainMonitor(req *UpdateDomainMonitorRequest) error {
	var result Response
	err := c.Put("/api/v1/monitor/domain", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("update domain monitor failed: %s", result.ErrMsg)
	}

	return nil
}

// UpdateDomainMonitorStatus 更新域名监控状态
func (c *Client) UpdateDomainMonitorStatus(req *UpdateDomainMonitorStatusRequest) error {
	var result Response
	err := c.Put("/api/v1/monitor/domain/status", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("update domain monitor status failed: %s", result.ErrMsg)
	}

	return nil
}

// DeleteDomainMonitor 删除域名监控
func (c *Client) DeleteDomainMonitor(monitorID int) error {
	req := &DeleteDomainMonitorRequest{ID: monitorID}

	var result Response
	err := c.Delete("/api/v1/monitor/domain", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("delete domain monitor failed: %s", result.ErrMsg)
	}

	return nil
}

// ListAlerts 获取告警列表
func (c *Client) ListAlerts(page, pageSize int) (*AlertListResponse, error) {
	params := url.Values{
		"page":     {strconv.Itoa(page)},
		"pageSize": {strconv.Itoa(pageSize)},
	}

	var result struct {
		Response
		Data AlertListResponse `json:"data"`
	}

	err := c.Get("/api/v1/monitor/domain/alerts", params, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("list alerts failed: %s", result.ErrMsg)
	}

	return &result.Data, nil
}
