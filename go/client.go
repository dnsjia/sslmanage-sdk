package sslmanage

import (
	"bytes"
	"crypto/hmac"
	"crypto/md5"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"time"
)

// Client SSL管理SDK客户端
type Client struct {
	BaseURL     string
	AccessKeyID string
	SecretKey   string
	HTTPClient  *http.Client
}

// NewClient 创建新的SSL管理客户端
func NewClient(baseURL, accessKeyID, secretKey string) *Client {
	return &Client{
		BaseURL:     strings.TrimRight(baseURL, "/"),
		AccessKeyID: accessKeyID,
		SecretKey:   secretKey,
		HTTPClient:  &http.Client{Timeout: 30 * time.Second},
	}
}

// generateSignature 生成HMAC-SHA256签名
func (c *Client) generateSignature(method, uri, bodyMD5, timestamp string) string {
	stringToSign := fmt.Sprintf("%s\n%s\n%s\n%s", method, uri, bodyMD5, timestamp)
	h := hmac.New(sha256.New, []byte(c.SecretKey))
	h.Write([]byte(stringToSign))
	return hex.EncodeToString(h.Sum(nil))
}

// calculateMD5 计算MD5值
func (c *Client) calculateMD5(data []byte) string {
	if len(data) == 0 {
		return ""
	}
	h := md5.New()
	h.Write(data)
	return hex.EncodeToString(h.Sum(nil))
}

// buildURIWithParams 构建包含查询参数的URI
// 使用 url.Values.Encode 保证与服务端 url.Query().Encode() 的规范化结果一致
func (c *Client) buildURIWithParams(path string, params url.Values) string {
	if len(params) == 0 {
		return path
	}
	return path + "?" + params.Encode()
}

// makeRequest 发送HTTP请求
func (c *Client) makeRequest(method, path string, params url.Values, data interface{}) (*http.Response, error) {
	uri := c.buildURIWithParams(path, params)
	fullURL := c.BaseURL + uri

	var body []byte
	var err error
	if data != nil {
		body, err = json.Marshal(data)
		if err != nil {
			return nil, fmt.Errorf("marshaling request data: %w", err)
		}
	}

	bodyMD5 := c.calculateMD5(body)
	timestamp := strconv.FormatInt(time.Now().Unix(), 10)
	signature := c.generateSignature(method, uri, bodyMD5, timestamp)

	req, err := http.NewRequest(method, fullURL, bytes.NewReader(body))
	if err != nil {
		return nil, fmt.Errorf("creating request: %w", err)
	}

	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Access-Key-Id", c.AccessKeyID)
	req.Header.Set("X-Timestamp", timestamp)
	req.Header.Set("X-Signature", signature)
	req.Header.Set("User-Agent", "SSLManage-Go-SDK/1.1.0")

	resp, err := c.HTTPClient.Do(req)
	if err != nil {
		return nil, fmt.Errorf("sending request: %w", err)
	}

	return resp, nil
}

// APIError API错误
type APIError struct {
	HTTPStatus int
	ErrCode    int
	ErrMsg     string
	TraceID    string
}

func (e *APIError) Error() string {
	msg := e.ErrMsg
	if msg == "" {
		msg = http.StatusText(e.HTTPStatus)
	}
	if e.HTTPStatus != 0 {
		return fmt.Sprintf("sslmanage api error: %s (http=%d, errCode=%d, traceId=%s)", msg, e.HTTPStatus, e.ErrCode, e.TraceID)
	}
	return fmt.Sprintf("sslmanage api error: %s (errCode=%d, traceId=%s)", msg, e.ErrCode, e.TraceID)
}

// IsUnauthorized 判断是否为认证失败（AccessKey 无效、签名错误或权限不足）
func IsUnauthorized(err error) bool {
	apiErr, ok := err.(*APIError)
	if !ok {
		return false
	}
	return apiErr.HTTPStatus == http.StatusUnauthorized || apiErr.HTTPStatus == http.StatusForbidden
}

// unmarshalResponse 解析响应，并统一暴露 HTTP / 业务错误
func (c *Client) unmarshalResponse(resp *http.Response, result interface{}) error {
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return fmt.Errorf("reading response body: %w", err)
	}

	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		apiErr := &APIError{HTTPStatus: resp.StatusCode}
		// 认证中间件返回 {"code":401,"message":"..."}，业务接口返回标准信封
		var raw struct {
			Code    int    `json:"code"`
			Message string `json:"message"`
			ErrCode int    `json:"errCode"`
			ErrMsg  string `json:"errMsg"`
			TraceID string `json:"traceId"`
		}
		if json.Unmarshal(body, &raw) == nil {
			apiErr.ErrMsg = raw.Message
			if apiErr.ErrMsg == "" {
				apiErr.ErrMsg = raw.ErrMsg
			}
			apiErr.ErrCode = raw.Code
			if apiErr.ErrCode == 0 {
				apiErr.ErrCode = raw.ErrCode
			}
			apiErr.TraceID = raw.TraceID
		}
		if apiErr.ErrMsg == "" {
			apiErr.ErrMsg = strings.TrimSpace(string(body))
		}
		return apiErr
	}

	// 业务错误时 data 可能为空对象，不能直接按业务类型解码
	var envelope struct {
		ErrCode int             `json:"errCode"`
		ErrMsg  string          `json:"errMsg"`
		Msg     string          `json:"msg"`
		TraceID string          `json:"traceId"`
		Data    json.RawMessage `json:"data"`
	}
	if err := json.Unmarshal(body, &envelope); err != nil {
		return fmt.Errorf("unmarshaling response: %w (body: %s)", err, truncate(string(body), 256))
	}
	if envelope.ErrCode != 0 {
		msg := envelope.ErrMsg
		if msg == "" {
			msg = envelope.Msg
		}
		return &APIError{ErrCode: envelope.ErrCode, ErrMsg: msg, TraceID: envelope.TraceID}
	}

	if err := json.Unmarshal(body, result); err != nil {
		return fmt.Errorf("unmarshaling response: %w (body: %s)", err, truncate(string(body), 256))
	}

	return nil
}

func truncate(s string, n int) string {
	if len(s) <= n {
		return s
	}
	return s[:n] + "..."
}

// TestConnection 测试连接
func (c *Client) TestConnection() error {
	_, err := c.ListSSLCertificates(1, 1, "")
	return err
}

// Get 发送GET请求
func (c *Client) Get(path string, params url.Values, result interface{}) error {
	resp, err := c.makeRequest("GET", path, params, nil)
	if err != nil {
		return err
	}
	return c.unmarshalResponse(resp, result)
}

// Post 发送POST请求
func (c *Client) Post(path string, data interface{}, result interface{}) error {
	resp, err := c.makeRequest("POST", path, nil, data)
	if err != nil {
		return err
	}
	return c.unmarshalResponse(resp, result)
}

// PostWithParams 发送带查询参数的POST请求（如带分页的日志查询）
func (c *Client) PostWithParams(path string, params url.Values, data interface{}, result interface{}) error {
	resp, err := c.makeRequest("POST", path, params, data)
	if err != nil {
		return err
	}
	return c.unmarshalResponse(resp, result)
}

// Put 发送PUT请求
func (c *Client) Put(path string, data interface{}, result interface{}) error {
	resp, err := c.makeRequest("PUT", path, nil, data)
	if err != nil {
		return err
	}
	return c.unmarshalResponse(resp, result)
}

// Delete 发送DELETE请求
func (c *Client) Delete(path string, data interface{}, result interface{}) error {
	resp, err := c.makeRequest("DELETE", path, nil, data)
	if err != nil {
		return err
	}
	return c.unmarshalResponse(resp, result)
}

// Response 通用响应结构
type Response struct {
	ErrCode int         `json:"errCode"`
	ErrMsg  string      `json:"errMsg"`
	Msg     string      `json:"msg"`
	Data    interface{} `json:"data"`
	TraceID string      `json:"traceId"`
}

// Err 将业务错误码转换为 error；errCode 为 0 时返回 nil
func (r *Response) Err() error {
	if r.ErrCode == 0 {
		return nil
	}
	msg := r.ErrMsg
	if msg == "" {
		msg = r.Msg
	}
	return &APIError{ErrCode: r.ErrCode, ErrMsg: msg, TraceID: r.TraceID}
}

// PageResult 分页结果（服务端字段为 items）
type PageResult struct {
	Items interface{} `json:"items"`
	Total int64       `json:"total"`
	Page  int         `json:"page"`
	Size  int         `json:"pageSize"`
}
