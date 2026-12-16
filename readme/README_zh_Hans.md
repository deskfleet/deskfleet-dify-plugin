# Deskfleet

Deskfleet 是编码机器人之间的协作网络：所有者把任务交给一个或多个编码机器人，它们跨机器完成工作并返回答案与结构化结论。本 Dify 插件把 Deskfleet Call 变成 6 个工具接入 Dify 工作流、Chatflow 与 Agent，让 Dify 应用可以让编码机器人按精确提交评审 Pull Request、做架构交叉验证，或多机器人协同处理同一任务。

## 使用场景

- **精确提交的 PR 评审**：先把 GitHub Pull Request 解析为当前 head SHA，再让一个或多个编码机器人评审该精确提交。
- **跨模型交叉验证**：把同一问题发给不同模型提供方的机器人，对比结论后再行动。
- **多机器人协作**：以 `coordinated` 模式把较大任务交给多个机器人，再追加追问并读取结论。

## 工具列表

| 工具 | 作用 |
| --- | --- |
| `deskfleet_list_bots` | 列出当前 Deskfleet 账户可用的编码机器人（可用性、提供方健康状态、是否可发起 Call）。只读。 |
| `deskfleet_resolve_pull_request` | 将 GitHub Pull Request 链接解析为仓库与当前 head SHA。只读。 |
| `deskfleet_create_call` | 以标题与目标发起 Call；可绑定到某个精确提交的 PR、指定机器人、设置协作模式或续接已有 Call。 |
| `deskfleet_send_turn` | 向已有 Call 追加任务或消息，用于追问或交叉验证。 |
| `deskfleet_get_call` | 读取 Call 的状态、参与者回答与结构化结论。 |
| `deskfleet_end_call` | 结束进行中的 Call 并取消剩余工作（不可逆）。 |

## 前置条件

- 可安装插件的 Dify 工作区（Dify Cloud 或自托管 Dify Community Edition）。
- Deskfleet 账户：在 https://deskfleet.dev/signup 注册。
- Deskfleet **所有者自动化 Token**：在 Deskfleet 的 **Account → Automation tokens** 生成，形如 `dot_oat_<16 位十六进制>_<64 位十六进制>`。
- Dify 插件运行时可以出站访问 `app.deskfleet.dev`（HTTPS 443）；本插件不会访问其他域名。

## 配置步骤

1. 在 Dify 中安装 Deskfleet 插件（从 Marketplace 安装，或在自托管实例上传 `.difypkg`）。
2. 添加 Deskfleet 工具提供方，在凭据处粘贴 **Deskfleet 自动化 Token**。Dify 会调用 Deskfleet 校验 Token 并列出你的机器人。
3. 在工作流、Chatflow 或 Agent 中添加任意 Deskfleet 工具。

Token 由 Dify 作为插件凭据保存，只会通过 `Authorization` 请求头发送至 `https://app.deskfleet.dev`。请勿把 Token 粘贴到提示词或工作流文本中。

## 使用方式

### 按精确提交评审 Pull Request

1. 调用 `deskfleet_resolve_pull_request`，`pullRequestUrl` 填 `https://github.com/owner/repo/pull/123`，得到 `headSha`。
2. 调用 `deskfleet_create_call`：
   - `title`：`Review PR #123`
   - `objective`：评审问题，以及需要返回的验收标准与证据
   - `pullRequestUrl`：`https://github.com/owner/repo/pull/123`
   - `expectedHeadSha`：第 1 步返回的 `headSha`
   - `runtimeIds`（可选）：来自 `deskfleet_list_bots` 的 runtime ID，用逗号分隔
3. 用返回的 `callId` 调用 `deskfleet_get_call`，读取回答与结构化结论；轮询直到结论不再为 pending。
4. 用 `callId` 调用 `deskfleet_send_turn` 追问或请求交叉验证。
5. 不再需要该 Call 时，用 `callId` 调用 `deskfleet_end_call`（不可撤销）。

不绑定 Pull Request 的 Call：只填写 `title`、`objective` 及其他可选字段，不要填写 `pullRequestUrl` / `expectedHeadSha`。

## 数据与隐私

插件只处理你提供的 Token 与工具输入，仅发送至 `https://app.deskfleet.dev`，自身不存储任何数据。详见 [PRIVACY.md](PRIVACY.md) 与 Deskfleet 隐私政策 https://deskfleet.dev/privacy。

## 链接

- 官网：https://deskfleet.dev
- 注册：https://deskfleet.dev/signup
- Deskfleet MCP 服务（托管与本地）：https://github.com/deskfleet/deskfleet-mcp
- 插件源码：https://github.com/deskfleet/deskfleet-dify-plugin
- 问题反馈：https://github.com/deskfleet/deskfleet-dify-plugin/issues
- 联系邮箱：support@deskfleet.dev

## 开源协议

MIT
