import AppKit
import Foundation
import Security

// MARK: - Config
struct LineItem: Codable {
    let label: String
    let path: String
}

struct PlatformConfig: Codable {
    let name: String
    let shortName: String
    let emoji: String
    let endpoint: String
    let type: String
    var apiKey: String?
    let totalPath: String?
    let lineItems: [LineItem]?
}

struct Config: Codable {
    var platforms: [PlatformConfig]
}

// MARK: - Balance result
struct PlatformResult {
    let config: PlatformConfig
    let total: Double
    let lines: [(String, Double)]
    let ok: Bool
}

// MARK: - API response models
struct DeepSeekBalanceInfo: Codable {
    let currency: String
    let total_balance: String
    let granted_balance: String
    let topped_up_balance: String
}
struct DeepSeekResponse: Codable {
    let is_available: Bool
    let balance_infos: [DeepSeekBalanceInfo]
}

struct KimiData: Codable {
    let available_balance: Double?
    let voucher_balance: Double?
    let cash_balance: Double?
}
struct KimiResponse: Codable {
    let data: KimiData?
}

struct OpenRouterData: Codable {
    let total_credits: Double?
    let total_usage: Double?
}
struct OpenRouterResponse: Codable {
    let data: OpenRouterData?
}

// ====================================================================
// Parser Registry
// ====================================================================

typealias Parser = (PlatformConfig, String) async -> PlatformResult?

func parseDeepSeek(_ cfg: PlatformConfig, _ key: String) async -> PlatformResult? {
    guard let url = URL(string: cfg.endpoint) else { return nil }
    var req = URLRequest(url: url, timeoutInterval: 10)
    req.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
    do {
        let (data, resp) = try await URLSession.shared.data(for: req)
        guard (resp as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        let d = try JSONDecoder().decode(DeepSeekResponse.self, from: data)
        let total = d.balance_infos.reduce(0.0) { $0 + (Double($1.total_balance) ?? 0) }
        var lines: [(String, Double)] = []
        for bi in d.balance_infos {
            lines.append(("充值余额", Double(bi.topped_up_balance) ?? 0))
            lines.append(("赠送余额", Double(bi.granted_balance) ?? 0))
        }
        return PlatformResult(config: cfg, total: total, lines: lines, ok: d.is_available)
    } catch { return nil }
}

func parseKimi(_ cfg: PlatformConfig, _ key: String) async -> PlatformResult? {
    guard let url = URL(string: cfg.endpoint) else { return nil }
    var req = URLRequest(url: url, timeoutInterval: 10)
    req.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
    do {
        let (data, resp) = try await URLSession.shared.data(for: req)
        guard (resp as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        let d = try JSONDecoder().decode(KimiResponse.self, from: data)
        let avail = d.data?.available_balance ?? 0
        return PlatformResult(config: cfg, total: avail, lines: [
            ("现金余额", d.data?.cash_balance ?? 0),
            ("代金券", d.data?.voucher_balance ?? 0),
        ], ok: avail > 0)
    } catch { return nil }
}

func parseOpenRouter(_ cfg: PlatformConfig, _ key: String) async -> PlatformResult? {
    guard let url = URL(string: cfg.endpoint) else { return nil }
    var req = URLRequest(url: url, timeoutInterval: 10)
    req.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
    do {
        let (data, resp) = try await URLSession.shared.data(for: req)
        guard (resp as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        let d = try JSONDecoder().decode(OpenRouterResponse.self, from: data)
        let total = d.data?.total_credits ?? 0
        let usage = d.data?.total_usage ?? 0
        return PlatformResult(config: cfg, total: total - usage, lines: [
            ("总充值", total),
            ("已消费", usage),
        ], ok: true)
    } catch { return nil }
}

// ── Generic parser ──

func valueAtPath(_ json: Any, _ path: String) -> Double? {
    let keys = path.split(separator: ".").map(String.init)
    var current: Any = json
    for key in keys {
        let parts = key.split(separator: "[", maxSplits: 1)
        let field = String(parts[0])
        guard let dict = current as? [String: Any] else { return nil }
        current = dict[field] as Any
        if parts.count > 1, let idxStr = parts[1].split(separator: "]").first, let idx = Int(idxStr) {
            guard let arr = current as? [Any], idx < arr.count else { return nil }
            current = arr[idx]
        }
    }
    if let num = current as? Double { return num }
    if let num = current as? Int { return Double(num) }
    if let str = current as? String, let num = Double(str) { return num }
    return nil
}

func parseGeneric(_ cfg: PlatformConfig, _ key: String) async -> PlatformResult? {
    guard let url = URL(string: cfg.endpoint),
          let totalPath = cfg.totalPath else { return nil }
    var req = URLRequest(url: url, timeoutInterval: 10)
    req.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
    do {
        let (data, resp) = try await URLSession.shared.data(for: req)
        guard (resp as? HTTPURLResponse)?.statusCode == 200 else { return nil }
        let json = try JSONSerialization.jsonObject(with: data)
        let total = valueAtPath(json, totalPath) ?? 0
        var lines: [(String, Double)] = []
        for li in cfg.lineItems ?? [] {
            lines.append((li.label, valueAtPath(json, li.path) ?? 0))
        }
        return PlatformResult(config: cfg, total: total, lines: lines, ok: true)
    } catch { return nil }
}

let parsers: [String: Parser] = [
    "deepseek": parseDeepSeek,
    "kimi": parseKimi,
    "openrouter": parseOpenRouter,
    "generic": parseGeneric,
]

// ====================================================================
// Keychain
// ====================================================================

func kcLabel(_ shortName: String) -> String {
    return "model-cost-monitor.\(shortName)"
}

func saveKeychain(_ shortName: String, _ key: String) {
    let label = kcLabel(shortName)
    deleteKeychain(shortName)
    let query: [String: Any] = [
        kSecClass as String: kSecClassGenericPassword,
        kSecAttrService as String: "model-cost-monitor",
        kSecAttrAccount as String: label,
        kSecValueData as String: key.data(using: .utf8)!,
        kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlock,
    ]
    SecItemAdd(query as CFDictionary, nil)
}

func loadKeychain(_ shortName: String) -> String? {
    let label = kcLabel(shortName)
    let query: [String: Any] = [
        kSecClass as String: kSecClassGenericPassword,
        kSecAttrService as String: "model-cost-monitor",
        kSecAttrAccount as String: label,
        kSecMatchLimit as String: kSecMatchLimitOne,
        kSecReturnData as String: true,
    ]
    var item: CFTypeRef?
    guard SecItemCopyMatching(query as CFDictionary, &item) == errSecSuccess,
          let data = item as? Data else { return nil }
    return String(data: data, encoding: .utf8)
}

func deleteKeychain(_ shortName: String) {
    let label = kcLabel(shortName)
    let query: [String: Any] = [
        kSecClass as String: kSecClassGenericPassword,
        kSecAttrService as String: "model-cost-monitor",
        kSecAttrAccount as String: label,
    ]
    SecItemDelete(query as CFDictionary)
}

// MARK: - Menu Bar App
class BalanceApp: NSObject, NSApplicationDelegate {
    var statusItem: NSStatusItem!
    var timer: Timer?
    var balances: [PlatformResult] = []
    var errors: [String] = []
    var selectedIndices: Set<Int> = []

    func applicationDidFinishLaunching(_ notification: Notification) {
        setupMenuBar()
        DispatchQueue.main.async { [weak self] in self?.fetchBalances() }
        timer = Timer.scheduledTimer(withTimeInterval: 300, repeats: true) { [weak self] _ in
            DispatchQueue.main.async { self?.fetchBalances() }
        }
    }

    func setupMenuBar() {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        statusItem.button?.title = "💰 --"
    }

    // ── 获取 Key：Keychain 优先，回退到配置明文 ──
    func getApiKey(_ cfg: PlatformConfig) -> String {
        if let kc = loadKeychain(cfg.shortName) { return kc }
        return cfg.apiKey ?? ""
    }

    // ── 迁移明文 Key 到 Keychain ──
    func importAllKeys(_ config: inout Config) -> Bool {
        var changed = false
        for i in 0..<config.platforms.count {
            let cfg = config.platforms[i]
            if let plainKey = cfg.apiKey, !plainKey.isEmpty {
                saveKeychain(cfg.shortName, plainKey)
                config.platforms[i].apiKey = nil
                changed = true
            }
        }
        if changed { saveConfig(config) }
        return changed
    }

    func fetchBalances() {
        Task {
            await doFetch()
            await MainActor.run { updateMenu() }
        }
    }

    func doFetch() async {
        let config = loadConfig()
        let prevCount = balances.count
        balances = []
        errors = []

        guard var config = config, !config.platforms.isEmpty else {
            await MainActor.run { statusItem.button?.title = "⚙️" }
            errors.append("编辑: \(configPath())")
            return
        }

        // 导入任何明文 Key
        let _ = importAllKeys(&config)

        for cfg in config.platforms {
            let key = getApiKey(cfg)
            guard !key.isEmpty else { continue }
            guard let parser = parsers[cfg.type] else {
                errors.append("\(cfg.name): 未知类型 \(cfg.type)")
                continue
            }
            if let r = await parser(cfg, key) {
                balances.append(r)
            } else {
                errors.append("\(cfg.name) 请求失败")
            }
        }

        if selectedIndices.isEmpty || balances.count != prevCount {
            selectedIndices = Set(0..<balances.count)
        }
    }

    func updateMenu() {
        let menu = NSMenu()

        // ── 上段：可选择通道 ──
        for (idx, b) in balances.enumerated() {
            let txt = String(format: "\(b.config.emoji) %@  ¥%.2f", b.config.name, b.total)
            let item = NSMenuItem(title: txt, action: #selector(togglePlatform(_:)), keyEquivalent: "")
            item.target = self
            item.tag = idx
            item.state = selectedIndices.contains(idx) ? .on : .off
            menu.addItem(item)
        }

        menu.addItem(.separator())

        // ── 明细 ──
        let detailHeader = NSMenuItem(title: "明细", action: nil, keyEquivalent: "")
        detailHeader.attributedTitle = NSAttributedString(
            string: "明细",
            attributes: [.font: NSFont.menuBarFont(ofSize: 11)]
        )
        detailHeader.isEnabled = false
        menu.addItem(detailHeader)

        for b in balances {
            let parts = b.lines.map { String(format: "%@ ¥%.2f", $0.0, $0.1) }.joined(separator: " · ")
            let txt = "\(b.config.emoji) \(parts)"
            let sub = NSMenuItem(title: txt, action: nil, keyEquivalent: "")
            menu.addItem(sub)
        }

        menu.addItem(.separator())

        if !errors.isEmpty {
            for e in errors {
                menu.addItem(NSMenuItem(title: "❌ \(e)", action: nil, keyEquivalent: ""))
            }
            menu.addItem(.separator())
        }

        // ── 操作 ──
        let refreshItem = NSMenuItem(title: "🔄 手动刷新", action: #selector(refreshNow), keyEquivalent: "r")
        refreshItem.target = self
        menu.addItem(refreshItem)

        menu.addItem(.separator())

        let editItem = NSMenuItem(title: "✏️ 编辑配置", action: #selector(openConfig), keyEquivalent: "")
        editItem.target = self
        menu.addItem(editItem)

        menu.addItem(.separator())

        let formatter = DateFormatter()
        formatter.dateFormat = "HH:mm"
        menu.addItem(NSMenuItem(title: "刷新: \(formatter.string(from: Date()))", action: nil, keyEquivalent: ""))
        menu.addItem(.separator())

        menu.addItem(NSMenuItem(title: "退出", action: #selector(quit), keyEquivalent: "q"))

        statusItem.menu = menu

        // ── 菜单栏标题 ──
        if balances.isEmpty && errors.isEmpty {
            statusItem.button?.title = "⚙️"
        } else if balances.isEmpty {
            statusItem.button?.title = "❌"
        } else if selectedIndices.isEmpty {
            statusItem.button?.title = "💰"
        } else {
            let sorted = balances.enumerated()
                .filter { selectedIndices.contains($0.offset) }
                .map { (_, b) -> String in
                    let warn = b.ok ? "" : "⚠️"
                    return String(format: "%@%@¥%.2f", warn, b.config.shortName, b.total)
                }
            statusItem.button?.title = sorted.joined(separator: " ")
        }
    }

    @objc func togglePlatform(_ sender: NSMenuItem) {
        let idx = sender.tag
        if selectedIndices.contains(idx) {
            selectedIndices.remove(idx)
        } else {
            selectedIndices.insert(idx)
        }
        let sorted = balances.enumerated()
            .filter { selectedIndices.contains($0.offset) }
            .map { (_, b) in
                let warn = b.ok ? "" : "⚠️"
                return String(format: "%@%@¥%.2f", warn, b.config.shortName, b.total)
            }
        statusItem.button?.title = sorted.isEmpty ? "💰" : sorted.joined(separator: " ")
        updateMenu()
    }

    @objc func refreshNow() {
        fetchBalances()
    }

    @objc func openConfig() {
        let proc = Process()
        proc.launchPath = "/usr/bin/open"
        proc.arguments = ["-t", configPath()]
        proc.launch()
    }

    @objc func quit() {
        NSApp.terminate(nil)
    }

    // MARK: - Config I/O
    func configPath() -> String {
        let home = FileManager.default.homeDirectoryForCurrentUser.path
        return "\(home)/.config/model-cost-monitor/config.json"
    }

    func loadConfig() -> Config? {
        let path = configPath()
        guard let data = try? Data(contentsOf: URL(fileURLWithPath: path)),
              let config = try? JSONDecoder().decode(Config.self, from: data) else {
            return nil
        }
        return config
    }

    func saveConfig(_ config: Config) {
        let path = configPath()
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .withoutEscapingSlashes]
        guard let data = try? encoder.encode(config) else { return }
        try? data.write(to: URL(fileURLWithPath: path))
    }
}

// MARK: - Entry
let app = NSApplication.shared
let delegate = BalanceApp()
app.delegate = delegate
app.setActivationPolicy(.accessory)
app.run()
