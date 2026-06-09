# model-cost-monitor

> macOS menu bar app for real-time AI platform balance monitoring — DeepSeek, Kimi, OpenRouter, and more

## Features

- Multi-platform balance display in macOS menu bar
- Toggle individual platforms on/off (persisted across restarts)
- Auto-refresh every 15 minutes + manual refresh (shortcut `R`)
- Detailed breakdown (topped-up / granted / cash / voucher)
- Auto-retry on startup failure (5s / 15s / 30s intervals)
- Config-driven — add new platforms by editing JSON, no code changes
- Native Swift, zero dependencies, ~380 lines

## Installation

```bash
# Compile
swiftc -o model-cost-monitor main.swift -framework AppKit -framework Foundation

# Package as .app
mkdir -p model-cost-monitor.app/Contents/MacOS
cp model-cost-monitor model-cost-monitor.app/Contents/MacOS/
cp Info.plist model-cost-monitor.app/Contents/
cp -r Resources/ model-cost-monitor.app/Contents/ 2>/dev/null
cp -R model-cost-monitor.app /Applications/

# Launch
open /Applications/model-cost-monitor.app
```

On first launch, you'll see `💰 --` in the menu bar. Configure your platforms next.

## Configuration

```bash
# Open config (or click "✏️ Edit Config" from the menu bar)
mkdir -p ~/.config/model-cost-monitor
cp config.example.json ~/.config/model-cost-monitor/config.json
open -t ~/.config/model-cost-monitor/config.json
```

Fill in your API keys under `platforms`, save, then click "🔄 Refresh".

The app automatically sets `chmod 600` on the config file (owner read/write only).

## Built-in Platforms

| type | Platform | Just fill in the key |
|------|----------|---------------------|
| `deepseek` | DeepSeek | ✅ |
| `kimi` | Kimi | ✅ |
| `openrouter` | OpenRouter | ✅ |
| `generic` | Any platform | Fill in `totalPath` + `lineItems` |

## Adding a Custom Platform (generic)

Add an entry to the `platforms` array:

```json
{
  "name": "OpenAI",
  "shortName": "O",
  "emoji": "🟢",
  "endpoint": "https://api.openai.com/dashboard/billing/usage",
  "type": "generic",
  "totalPath": "hard_limit_usd",
  "lineItems": [
    { "label": "Usage", "path": "total_usage" }
  ]
}
```

- `totalPath`: JSON path to the balance field, dot-separated (e.g. `data.balance`)
- `lineItems[].path`: JSON path for each detail line
- Array index syntax supported: `items[0].value`

## Security

| Layer | Measure |
|-------|---------|
| Storage | API keys in `~/.config/model-cost-monitor/config.json` (`chmod 600`, owner-only) |
| Transport | HTTPS direct to each platform API, no third-party servers |
| Privacy | No telemetry, no analytics, no auto-update, no background networking (except API queries) |
| Code | Open source, auditable, ~380 lines of Swift |

## License

MIT
