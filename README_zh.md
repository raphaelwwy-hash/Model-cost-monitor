# model-cost-monitor

> macOS 菜单栏 AI 平台余额监控 — DeepSeek / Kimi / OpenRouter 余额实时追踪

## 功能

- 多平台余额实时显示在 macOS 菜单栏
- 多选通道，自由组合展示（勾选状态持久化，重启不丢）
- 每 15 分钟自动刷新 + 手动刷新（快捷键 `R`）
- 拆分明细（充值余额 / 赠送余额 / 现金余额 / 代金券）
- 启动失败自动重试（间隔 5s / 15s / 30s）
- 配置驱动 — 加新平台只改 JSON，不改代码
- 原生 Swift 编写，零外部依赖，约 380 行

## 安装

```bash
# 编译
swiftc -o model-cost-monitor main.swift -framework AppKit -framework Foundation

# 打包 .app
mkdir -p model-cost-monitor.app/Contents/MacOS
cp model-cost-monitor model-cost-monitor.app/Contents/MacOS/
cp Info.plist model-cost-monitor.app/Contents/
cp -r Resources/ model-cost-monitor.app/Contents/ 2>/dev/null
cp -R model-cost-monitor.app /Applications/

# 运行
open /Applications/model-cost-monitor.app
```

首次运行后在菜单栏出现 `💰 --`，此时需要配置平台。

## 配置

```bash
# 打开配置（也可以从菜单栏点「✏️ 编辑配置」）
mkdir -p ~/.config/model-cost-monitor
cp config.example.json ~/.config/model-cost-monitor/config.json
open -t ~/.config/model-cost-monitor/config.json
```

在 `platforms` 数组中填入各平台的 API Key，存盘后点「🔄 手动刷新」即可。

App 自动对配置文件设置 `chmod 600`（仅当前用户可读写）。

## 预置平台

| type | 平台 | 只需填 Key |
|------|------|-----------|
| `deepseek` | DeepSeek | ✅ |
| `kimi` | Kimi | ✅ |
| `openrouter` | OpenRouter | ✅ |
| `generic` | 任意平台 | 需填 `totalPath` + `lineItems` |

## 添加新平台（generic）

在 `platforms` 数组追加一条：

```json
{
  "name": "OpenAI",
  "shortName": "O",
  "emoji": "🟢",
  "endpoint": "https://api.openai.com/dashboard/billing/usage",
  "type": "generic",
  "totalPath": "hard_limit_usd",
  "lineItems": [
    { "label": "已用额度", "path": "total_usage" }
  ]
}
```

- `totalPath`：JSON 中余额字段的路径，支持点号分隔（如 `data.balance`）
- `lineItems[].path`：明细字段路径
- 支持数组索引语法：`items[0].value`

## 安全模型

| 层级 | 措施 |
|------|------|
| 存储 | API Key 存 `~/.config/model-cost-monitor/config.json`（`chmod 600`，仅当前用户可读写） |
| 传输 | 仅 HTTPS 直连各平台 API，不经过第三方服务器 |
| 隐私 | 无遥测、无分析、无自动更新、无后台联网（除查询 API 外） |
| 代码 | 开源可审计，约 380 行 Swift |

## License

MIT
