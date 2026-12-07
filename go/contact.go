package sslmanage

import (
	"fmt"
)

// Contact 联系人
type Contact struct {
	ID           int      `json:"id"`
	Name         string   `json:"name"`
	Email        string   `json:"email"`
	Phone        string   `json:"phone"`
	WebhookURL   string   `json:"webhookUrl"`
	IsVerified   bool     `json:"isVerified"`
	ContactGroup []string `json:"contactGroup"`
	CreatedAt    string   `json:"createdAt"`
	UpdatedAt    string   `json:"updatedAt"`
}

// ContactGroup 联系人组
type ContactGroup struct {
	ID        int              `json:"id"`
	Name      string           `json:"name"`
	Describe  string           `json:"describe"`
	CreatedAt string           `json:"createdAt"`
	UpdatedAt string           `json:"updatedAt"`
	Contacts  []ContactInGroup `json:"contacts"`
}

// ContactInGroup 联系人组中的联系人
type ContactInGroup struct {
	ID         int    `json:"id"`
	Name       string `json:"name"`
	Phone      string `json:"phone"`
	Email      string `json:"email"`
	WebhookURL string `json:"webhookUrl"`
}

// CreateContactRequest 创建联系人请求
type CreateContactRequest struct {
	Name       string `json:"name"`
	Email      string `json:"email"`
	Phone      string `json:"phone"`
	WebhookURL string `json:"webhookUrl"`
}

// UpdateContactRequest 更新联系人请求
type UpdateContactRequest struct {
	ID         int    `json:"id"`
	Email      string `json:"email"`
	Phone      string `json:"phone"`
	WebhookURL string `json:"webhookUrl"`
}

// DeleteContactRequest 删除联系人请求
type DeleteContactRequest struct {
	ID int `json:"id"`
}

// CreateContactGroupRequest 创建联系人组请求
type CreateContactGroupRequest struct {
	Name       string `json:"name"`
	ContactIDs []int  `json:"contactIds"`
	Describe   string `json:"describe"`
}

// UpdateContactGroupRequest 更新联系人组请求
type UpdateContactGroupRequest struct {
	ID         int    `json:"id"`
	ContactIDs []int  `json:"contactIds"`
	Describe   string `json:"describe"`
}

// DeleteContactGroupRequest 删除联系人组请求
type DeleteContactGroupRequest struct {
	ID int `json:"id"`
}

// ContactListResponse 联系人列表响应
type ContactListResponse struct {
	Items    []Contact `json:"items"`
	Total    int64     `json:"total"`
	Page     int       `json:"page"`
	PageSize int       `json:"pageSize"`
}

// CreateContact 创建联系人
// 服务端创建接口不返回实体，这里回查列表以补齐 ID；回查失败时返回请求内容（ID 为 0）。
func (c *Client) CreateContact(req *CreateContactRequest) (*Contact, error) {
	var result Response
	if err := c.Post("/api/v1/contact", req, &result); err != nil {
		return nil, err
	}

	created := &Contact{
		Name:       req.Name,
		Email:      req.Email,
		Phone:      req.Phone,
		WebhookURL: req.WebhookURL,
	}

	list, err := c.ListContacts(1, 1000)
	if err != nil {
		return created, nil
	}
	var found *Contact
	for i := range list.Items {
		item := list.Items[i]
		if item.Name != req.Name || item.Email != req.Email || item.Phone != req.Phone {
			continue
		}
		if found == nil || item.ID > found.ID {
			found = &item
		}
	}
	if found == nil {
		return created, nil
	}
	return found, nil
}

// ListContacts 获取联系人列表
// 服务端返回全量数组且忽略分页参数，这里按 page/pageSize 在客户端分页。
func (c *Client) ListContacts(page, pageSize int) (*ContactListResponse, error) {
	if page < 1 {
		page = 1
	}
	if pageSize < 1 {
		pageSize = 100
	}
	var result struct {
		Response
		Data []Contact `json:"data"`
	}

	err := c.Get("/api/v1/contact", nil, &result)
	if err != nil {
		return nil, err
	}

	contacts := result.Data
	if contacts == nil {
		contacts = []Contact{}
	}
	total := len(contacts)
	start := (page - 1) * pageSize
	if start > total {
		start = total
	}
	end := start + pageSize
	if end > total {
		end = total
	}

	return &ContactListResponse{
		Items:    contacts[start:end],
		Total:    int64(total),
		Page:     page,
		PageSize: pageSize,
	}, nil
}

// UpdateContact 更新联系人
func (c *Client) UpdateContact(req *UpdateContactRequest) error {
	var result Response
	err := c.Put("/api/v1/contact", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("update contact failed: %s", result.ErrMsg)
	}

	return nil
}

// DeleteContact 删除联系人
func (c *Client) DeleteContact(contactID int) error {
	req := &DeleteContactRequest{ID: contactID}

	var result Response
	err := c.Delete("/api/v1/contact", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("delete contact failed: %s", result.ErrMsg)
	}

	return nil
}

// CreateContactGroup 创建联系人组
// 服务端创建接口不返回实体，这里回查列表以补齐 ID。
func (c *Client) CreateContactGroup(req *CreateContactGroupRequest) (*ContactGroup, error) {
	var result Response
	if err := c.Post("/api/v1/contact/group", req, &result); err != nil {
		return nil, err
	}

	created := &ContactGroup{Name: req.Name, Describe: req.Describe}
	groups, err := c.ListContactGroups()
	if err != nil {
		return created, nil
	}
	var found *ContactGroup
	for i := range groups {
		group := groups[i]
		if group.Name != req.Name || group.Describe != req.Describe {
			continue
		}
		if found == nil || group.ID > found.ID {
			found = &group
		}
	}
	if found == nil {
		return created, nil
	}
	return found, nil
}

// ListContactGroups 获取联系人组列表
func (c *Client) ListContactGroups() ([]ContactGroup, error) {
	var result struct {
		Response
		Data []ContactGroup `json:"data"`
	}

	err := c.Get("/api/v1/contact/groups", nil, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("list contact groups failed: %s", result.ErrMsg)
	}

	return result.Data, nil
}

// GetContactGroup 获取联系人组详情
func (c *Client) GetContactGroup(groupID int) (*ContactGroup, error) {
	var result struct {
		Response
		Data ContactGroup `json:"data"`
	}

	err := c.Get(fmt.Sprintf("/api/v1/contact/group/%d", groupID), nil, &result)
	if err != nil {
		return nil, err
	}

	if result.ErrCode != 0 {
		return nil, fmt.Errorf("get contact group failed: %s", result.ErrMsg)
	}

	return &result.Data, nil
}

// UpdateContactGroup 更新联系人组
func (c *Client) UpdateContactGroup(req *UpdateContactGroupRequest) error {
	var result Response
	err := c.Put("/api/v1/contact/group", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("update contact group failed: %s", result.ErrMsg)
	}

	return nil
}

// DeleteContactGroup 删除联系人组
func (c *Client) DeleteContactGroup(groupID int) error {
	req := &DeleteContactGroupRequest{ID: groupID}

	var result Response
	err := c.Delete("/api/v1/contact/group", req, &result)
	if err != nil {
		return err
	}

	if result.ErrCode != 0 {
		return fmt.Errorf("delete contact group failed: %s", result.ErrMsg)
	}

	return nil
}
