package sslmanage

import (
	"encoding/json"
	"fmt"
	"reflect"
)

// mapToStruct 将map转换为结构体
func mapToStruct(data interface{}, result interface{}) error {
	jsonData, err := json.Marshal(data)
	if err != nil {
		return fmt.Errorf("序列化数据失败: %w", err)
	}

	if err := json.Unmarshal(jsonData, result); err != nil {
		return fmt.Errorf("反序列化数据失败: %w", err)
	}

	return nil
}

// structToMap 将结构体转换为map
func structToMap(obj interface{}) (map[string]interface{}, error) {
	result := make(map[string]interface{})

	v := reflect.ValueOf(obj)
	if v.Kind() == reflect.Ptr {
		v = v.Elem()
	}

	if v.Kind() != reflect.Struct {
		return nil, fmt.Errorf("参数不是结构体类型")
	}

	t := v.Type()
	for i := 0; i < v.NumField(); i++ {
		field := t.Field(i)
		value := v.Field(i)

		// 跳过未导出的字段
		if !value.CanInterface() {
			continue
		}

		// 获取json标签
		tag := field.Tag.Get("json")
		if tag == "" || tag == "-" {
			continue
		}

		// 处理json标签（去掉omitempty等选项）
		fieldName := tag
		if commaIndex := len(tag); commaIndex > 0 {
			for j, char := range tag {
				if char == ',' {
					fieldName = tag[:j]
					break
				}
			}
		}

		result[fieldName] = value.Interface()
	}

	return result, nil
}

// ErrorResponse 错误响应
type ErrorResponse struct {
	Code int    `json:"code"`
	Msg  string `json:"msg"`
}

func (e *ErrorResponse) Error() string {
	return fmt.Sprintf("API错误 [%d]: %s", e.Code, e.Msg)
}
