# 调试与修复报告：API Key "Illegal header value" 错误

## 1. 问题描述
用户在启动项目后，前端对话出现如下错误：
```
Error querying model moonshotai/kimi-k2-thinking: Illegal header value b'Bearer '
Error querying model google/gemini-2.5-flash: Illegal header value b'Bearer '
...
```
这表明 HTTP 请求头中的 `Authorization` 字段值非法，具体表现为 `Bearer ` 后面缺少了 API Key。

## 2. 排查过程

### 2.1 初步分析
错误信息 `Illegal header value b'Bearer '` 说明程序在构建请求头时，尝试读取一个 API Key 变量，但该变量为空字符串或 `None`。

### 2.2 代码审查
我检查了后端的核心代码文件：

1.  **`backend/config.py`**:
    *   该文件正确定义了多个厂商的 API Key（`MOONSHOT_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`）。
    *   它还定义了一个 `API_ENDPOINTS` 字典，包含了不同厂商的 Base URL 和认证格式。
    *   但是，`OPENROUTER_API_KEY` 被设置为 `os.getenv("OPENROUTER_API_KEY", "")`，如果环境变量未设置，默认为空。

2.  **`backend/openrouter.py`**:
    *   **问题根源发现**：该文件原本的实现非常简单，它**硬编码**了使用 `OPENROUTER_API_KEY` 来处理**所有**模型的请求。
    *   代码逻辑如下：
        ```python
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            ...
        }
        ```
    *   由于用户使用的是各厂商的官方 Key（Moonshot, Google, DeepSeek），而没有配置 OpenRouter 的 Key，导致 `OPENROUTER_API_KEY` 为空，从而生成了非法的 Header `Bearer `。
    *   此外，该文件完全忽略了 `config.py` 中精心配置的 `API_ENDPOINTS` 路由规则。

## 3. 解决方案

为了在不改变核心功能的前提下修复此问题，我重写了 `backend/openrouter.py` 的请求逻辑，使其能够根据模型名称动态选择正确的 API Key 和 Endpoint。

### 3.1 核心改动
1.  **引入配置**：从 `config.py` 导入 `API_ENDPOINTS`。
2.  **实现路由逻辑**：增加了 `get_provider_config` 函数。
    *   当模型名为 `moonshotai/xxx` 时，自动匹配到 Moonshot 的配置。
    *   当模型名为 `google/xxx` 时，自动匹配到 Google 的配置。
    *   当模型名为 `deepseek/xxx` 时，自动匹配到 DeepSeek 的配置。
3.  **适配 Google Gemini 协议**：
    *   OpenAI 格式（Moonshot/DeepSeek 使用）和 Google Gemini 官方 API 的请求格式不同。
    *   我在代码中增加了针对 Google 厂商的特殊处理：
        *   **URL**: 使用 `generativelanguage.googleapis.com`。
        *   **Header**: 使用 `x-goog-api-key` 而不是 `Authorization`。
        *   **Payload**: 将 `messages` 转换为 Gemini 需要的 `contents` 格式。

### 3.2 修复后的逻辑流
现在，当发起一个请求（例如请求 `google/gemini-2.5-pro`）时：
1.  代码检测到前缀 `google`。
2.  从 `config.py` 读取 `GEMINI_API_KEY`。
3.  构建针对 Google API 的请求。
4.  成功获取响应。

对于 Moonshot 和 DeepSeek，同理使用各自的官方 Key 和 OpenAI 兼容接口。

## 4. 总结
该修复确保了项目能够直接使用用户在 `.env` 中配置的官方 API Key，而不再强制依赖 OpenRouter 中转，彻底解决了 Header 非法的问题。
