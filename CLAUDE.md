# apifox-import-mcp

MCP server 提供 Apifox 导入功能。

## 可用工具

### import_openapi
导入 OpenAPI 文档到 Apifox 项目。

**参数：**
- `file_path`（必需）：OpenAPI YAML/JSON 文件的绝对路径
- `delete_unmatched`（可选）：是否删除未匹配资源，默认 `true`
- `api_overwrite_mode`（可选）：API 覆盖模式，默认 `"methodAndPath"`
  - 选项：`"methodAndPath"`、`"ignore"`、`"all"`
- `schema_overwrite_mode`（可选）：Schema 覆盖模式，默认 `"title"`
  - 选项：`"title"`、`"ignore"`、`"all"`

**返回值：**
```json
{
  "status": "success",
  "data": {
    "api": {"created": N, "updated": N, "errors": N, "ignored": N},
    "folder": {"created": N, "updated": N}
  }
}
```

### validate_openapi
验证 OpenAPI 文件有效性并提取统计信息。

**参数：**
- `file_path`（必需）：OpenAPI 文件的绝对路径

**返回值：**
```json
{
  "status": "success",
  "data": {
    "file": "/path/to/file.yaml",
    "size": "25.3 KB",
    "format": "YAML",
    "version": "3.0.3",
    "endpoints": 5,
    "schemas": 12,
    "tags": ["Tag1", "Tag2"]
  }
}
```

## 配置要求

环境变量：
- `APIFOX_PROJECT_ID`（必需）：Apifox 项目 ID
- `APIFOX_ACCESS_TOKEN`（必需）：Apifox 访问令牌
- `APIFOX_API_BASE`（可选）：API 基础 URL，默认 `https://api.apifox.com/api/v1`

## 使用示例

**导入 OpenAPI 文件：**
```
用户：将 /Users/flink/gongsi/newapi-openapi-openai.yaml 导入到 Apifox
Claude：正在调用 import_openapi 工具...
```

**验证 OpenAPI 文件：**
```
用户：验证 /Users/flink/gongsi/newapi-openapi-openai.yaml 文件
Claude：正在调用 validate_openapi 工具...
```

## 错误处理

所有工具返回结构化 JSON 响应：
- 成功：`{"status": "success", "data": {...}}`
- 失败：`{"status": "error", "message": "错误描述"}`

常见错误：
- `"File not found: ..."` - 文件不存在
- `"Invalid OpenAPI format: ..."` - 文件格式无效
- `"HTTP 401: ..."` - 访问令牌无效
- `"HTTP 404: ..."` - 项目 ID 无效
