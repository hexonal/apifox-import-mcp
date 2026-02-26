# apifox-import-mcp

一个用于将 OpenAPI 文档导入 Apifox 的 Model Context Protocol (MCP) 服务器。

## 功能特性

- **导入 OpenAPI 到 Apifox**：直接将 OpenAPI YAML/JSON 文件导入到您的 Apifox 项目
- **验证 OpenAPI 文件**：验证并提取 OpenAPI 文档的统计信息
- **简易配置**：通过 `.mcp.json` 中的环境变量进行配置
- **异步操作**：使用 async/await 构建，性能优化
- **错误处理**：提供详细的错误消息，便于故障排查

## 安装

### 使用 uvx + Git（推荐）

```bash
uvx --from git+https://github.com/hexonal/apifox-import-mcp.git apifox-import-mcp
```

### 从源码安装

```bash
git clone https://github.com/hexonal/apifox-import-mcp.git
cd apifox-import-mcp
pip install -e .
```

## 配置

在您的 `.mcp.json` 中添加：

```json
{
  "mcpServers": {
    "apifox-import": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/hexonal/apifox-import-mcp.git",
        "apifox-import-mcp"
      ],
      "env": {
        "APIFOX_PROJECT_ID": "your-project-id",
        "APIFOX_ACCESS_TOKEN": "your-access-token"
      }
    }
  }
}
```

如果你使用的是 fork 仓库，请把 `hexonal/apifox-import-mcp.git` 替换成你自己的仓库地址。

### 环境变量

| 变量 | 必需 | 描述 | 默认值 |
|------|------|------|--------|
| `APIFOX_PROJECT_ID` | 是 | Apifox 项目 ID | - |
| `APIFOX_ACCESS_TOKEN` | 是 | Apifox 访问令牌 | - |
| `APIFOX_API_BASE` | 否 | API 基础 URL | `https://api.apifox.com/api/v1` |

## 工具

### import_openapi

将 OpenAPI 文档导入 Apifox 项目。

**参数：**
- `file_path`（必需）：OpenAPI YAML/JSON 文件的绝对路径
- `delete_unmatched`（可选）：是否删除未匹配的资源（默认：`true`）
- `api_overwrite_mode`（可选）：API 覆盖模式（默认：`"methodAndPath"`）
  - 选项：`"methodAndPath"`、`"ignore"`、`"all"`
- `schema_overwrite_mode`（可选）：Schema 覆盖模式（默认：`"title"`）
  - 选项：`"title"`、`"ignore"`、`"all"`

**返回值：**
```json
{
  "status": "success",
  "data": {
    "api": {
      "created": 5,
      "updated": 2,
      "errors": 0,
      "ignored": 0
    },
    "folder": {
      "created": 3,
      "updated": 1
    }
  }
}
```

**使用示例：**
```
用户：将 /path/to/openapi.yaml 的 OpenAPI 文件导入到 Apifox
Claude：正在调用 import_openapi 工具...
```

### validate_openapi

验证 OpenAPI 文件并提取统计信息。

**参数：**
- `file_path`（必需）：OpenAPI YAML/JSON 文件的绝对路径

**返回值：**
```json
{
  "status": "success",
  "data": {
    "file": "/path/to/openapi.yaml",
    "size": "25.3 KB",
    "format": "YAML",
    "version": "3.0.3",
    "endpoints": 5,
    "schemas": 12,
    "tags": ["Tag1", "Tag2"]
  }
}
```

**使用示例：**
```
用户：验证 /path/to/openapi.yaml 的 OpenAPI 文件
Claude：正在调用 validate_openapi 工具...
```

## 故障排查

### 错误："APIFOX_PROJECT_ID not set"

确保您的 `.mcp.json` 包含 `APIFOX_PROJECT_ID` 环境变量。

### 错误："File not found: /path/to/file.yaml"

验证文件路径是否正确，文件是否存在。请使用绝对路径，而非相对路径。

### 错误："Invalid OpenAPI format"

确保您的文件是有效的 YAML 或 JSON，并符合 OpenAPI 规范。

### 错误："HTTP 401: Invalid access token"

检查您的 `APIFOX_ACCESS_TOKEN` 是否正确且未过期。

### 错误："HTTP 404: Project not found"

验证您的 `APIFOX_PROJECT_ID` 是否正确。

## 开发

### 设置

```bash
git clone https://github.com/hexonal/apifox-import-mcp.git
cd apifox-import-mcp
pip install -e ".[dev]"
```

### 运行测试

```bash
pytest tests/ -v
```

### 代码格式化

```bash
black .
isort .
```

### 类型检查

```bash
mypy apifox_import_mcp/
```

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件。

## 贡献

欢迎贡献！请在 GitHub 上提交 issue 或 pull request。

## 链接

- [GitHub 仓库](https://github.com/hexonal/apifox-import-mcp)
- [Apifox API 文档](https://apifox.com/apidoc/)
- [Model Context Protocol](https://github.com/anthropics/mcp)
