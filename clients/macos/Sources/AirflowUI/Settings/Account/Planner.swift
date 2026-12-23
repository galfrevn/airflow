import AirflowProtocol
import SwiftUI

private enum Words {
    static let readFailed = Phrase("I couldn't read what the planner uses on this Mac.",
                                   "No pude leer lo que usa el planificador en esta Mac.")
    static let saveFailed = Phrase("I couldn't save this on the Mac.", "No pude guardar esto en la Mac.")
}

private enum Failure {
    case read
    case save

    var text: Phrase {
        switch self {
        case .read: Words.readFailed
        case .save: Words.saveFailed
        }
    }
}

/// The account page: the account that plans now, what it plans with and what the month costs.
struct Planner: View {
    let guide: Guide
    var storage: any UsageStorage = UsageDatabase()
    var sample: AccountSample?
    @State private var policy: IntelligencePolicy
    @State private var policyLoaded: Bool
    @State private var states: [Account: ConnectionState]
    @State private var connections = AccountConnections(validatesOnSave: true)
    @State private var showingBudget = false
    @State private var usage: AccountUsage
    @State private var failure: Failure?
    @State private var listedVendor: Vendor?

    init(guide: Guide, storage: any UsageStorage = UsageDatabase(), sample: AccountSample? = nil) {
        self.guide = guide
        self.storage = storage
        self.sample = sample
        _policy = State(initialValue: sample?.policy ?? IntelligencePolicy())
        _policyLoaded = State(initialValue: sample != nil)
        _states = State(initialValue: sample?.states ?? [:])
        _usage = State(initialValue: sample?.usage ?? AccountUsage())
    }

    private var strings: Strings { guide.strings }
    private var active: Account { guide.selectedPlanner }
    private var models: [PlannerModel] {
        if let sample, !sample.models.isEmpty { return sample.plannerModels }

        return active.menuModels
    }

    var body: some View {
        VStack(alignment: .leading, spacing: SettingsDesign.pageGap) {
            AccountCard(guide: guide, account: active, state: states[active], model: modelName,
                        firstLineMilliseconds: usage.firstLineMilliseconds, change: changeAccount)
            if PlannerAccount.isPolicyAccount(active) {
                PlannerCard(strings: strings, account: active, policy: policy, models: models,
                            chooseFromProvider: chooseFromProvider, save: save)
                WorkCard(strings: strings, account: active, policy: policy, states: states, models: models, save: save)
            } else if active != .auto {
                PlannerVendorCard(strings: strings, model: modelName, change: chooseFromProvider ?? changeAccount)
            }
            BudgetCard(strings: strings, limitDollars: Double(policy.limitCents) / 100,
                       alertPercent: policy.alertPercent, spent: usage.budget?.spent ?? 0,
                       warned: usage.budget?.warned ?? false) { showingBudget = true }
            if let failure { SettingsNotice(strings(failure.text)) }
        }
        .task { await load() }
        .onChange(of: active) { _, account in
            reselect(account)
            Task { await readFirstLine() }
        }
        .onChange(of: policy.model) { _, _ in Task { await readFirstLine() } }
        .sheet(isPresented: $showingBudget) { budgetSheet }
        .sheet(item: $listedVendor) { vendor in
            LocalModelSheet(guide: guide, vendor: vendor, select: use, dismiss: { listedVendor = nil })
        }
    }

    private var modelName: String {
        if active == .auto { return strings.intelligence(.automatic) }
        if let vendor = AccountVendor(active) { return vendor.modelLabel(strings: strings) }

        let menu = ModelMenu(models: models, role: .general)

        return menu.model(id: policy.model)?.name ?? strings.intelligence(.automatic)
    }

    /// Opens the provider's own model list, or nil when the account is not one a key or a local server gives.
    private var chooseFromProvider: (() -> Void)? {
        let name = ProviderDirectory.accountName(of: active.rawValue)
        guard let vendor = guide.vendors.first(where: { ProviderDirectory.account(of: $0).rawValue == name }),
              vendor.local || vendor.keyEnv != nil else { return nil }

        return { listedVendor = vendor }
    }

    private func use(_ account: Account) {
        ProviderModelMemory().remember(account)
        var changes = Changes(\.account, account)
        changes.cloud = .auto
        Task { await guide.select(changes) }
    }

    private func changeAccount() {
        guide.page = .providers
    }

    private var budgetSheet: some View {
        BudgetSheet(strings: strings, policy: policy, save: { updated in
            showingBudget = false
            save(updated)
        }, cancel: { showingBudget = false })
    }

    private func reselect(_ account: Account) {
        guard policyLoaded else { return }

        policy = PlannerPolicy.aligned(policy, to: account)
    }

    private func save(_ updated: IntelligencePolicy) {
        switch PlannerPolicy.save(updated, to: IntelligencePolicy.location, isLoaded: policyLoaded) {
        case .saved:
            policy = updated
            failure = nil
        case .readFailed:
            failure = .read
            return
        case .saveFailed:
            failure = .save
            return
        }

        guard let changes = PlannerPolicy.guideChanges(for: active) else { return }

        Task { await guide.select(changes) }
    }

    private func load() async {
        guard sample == nil else { return }

        if let loaded = PlannerPolicy.load(from: IntelligencePolicy.location) {
            policyLoaded = true
            policy = PlannerPolicy.aligned(loaded, to: active)
            failure = nil
        } else {
            policyLoaded = false
            failure = .read
        }
        for account in Account.gateways + Account.subscriptions {
            states[account] = state(of: account)
        }
        usage.budget = await AccountUsage.readBudget(storage)
        await readFirstLine()
    }

    private func readFirstLine() async {
        guard sample == nil else { return }

        let request = PlannerAccount.latencyRequest(for: active, policy: policy)
        usage.firstLineMilliseconds = nil
        guard let request,
              let milliseconds = await AccountUsage.firstLine(account: request.account, model: request.model,
                                                             storage: storage) else { return }
        guard PlannerAccount.latencyRequest(for: active, policy: policy) == request else { return }

        usage.firstLineMilliseconds = milliseconds
    }

    private func state(of account: Account) -> ConnectionState {
        let summary = connections.summary(account.rawValue)
        guard account == active, summary != .quota else { return summary }

        return account.requiresKey && summary == .missing ? .unverified : .connected
    }
}
