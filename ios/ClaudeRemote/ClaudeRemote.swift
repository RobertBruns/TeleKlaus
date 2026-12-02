import ActivityKit
import AVFoundation
import CallKit
import OSLog
import PushKit
import Speech
import Security
import SwiftUI
import UserNotifications

private struct Session: Decodable, Identifiable {
    let id: String
    let project: String
    var mode: String
}

private struct Question: Decodable, Identifiable {
    let id: String
    let prompt: String
}

private struct Batch: Decodable, Identifiable {
    let id: String
    let session: String
    let summary: String
    let state: String
    let questions: [Question]
}

private struct Event: Decodable, Identifiable {
    let id: String
    let seq: Int
    let session: String
    let kind: String
    let subject: String
    let detail: String?
    let at: Double?

    var title: String {
        switch kind {
        case "question": "Frage gestellt"
        case "decision": "Antwort gesendet"
        case "acknowledged": "Claude hat bestätigt"
        case "complete": "Fertig"
        case "error": "Fehler"
        case "attention": "Claude wartet"
        case "resumed": "Claude arbeitet weiter"
        default: "Ereignis"
        }
    }
}

private struct AnswerRow: Encodable {
    let question_id: String
    var action = "answer"
    var text = ""
}

private struct Submission: Encodable {
    let id: UUID
    let answers: [AnswerRow]
}

private struct AppError: LocalizedError {
    let errorDescription: String?
    init(_ description: String) { errorDescription = description }
}

private enum Credentials {
    static var query: [String: Any] {
        [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: "ClaudeRemote",
         kSecAttrAccount as String: "dispatcher-token"]
    }

    static func load() -> String {
        var lookup = query
        lookup[kSecReturnData as String] = true
        var result: CFTypeRef?
        guard SecItemCopyMatching(lookup as CFDictionary, &result) == errSecSuccess,
              let data = result as? Data else { return "" }
        return String(decoding: data, as: UTF8.self)
    }

    static func save(_ token: String) throws {
        let data = Data(token.utf8)
        let attributes = [kSecValueData as String: data,
                          kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly] as [String: Any]
        var status = SecItemUpdate(query as CFDictionary, attributes as CFDictionary)
        if status == errSecItemNotFound {
            var entry = query
            entry[kSecValueData as String] = data
            entry[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly
            status = SecItemAdd(entry as CFDictionary, nil)
        }
        guard status == errSecSuccess else { throw AppError("Der Schlüsselbund konnte das Token nicht speichern.") }
    }
}

private final class NoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

@MainActor
private final class Store: ObservableObject {
    @Published var url = UserDefaults.standard.string(forKey: "dispatcherURL") ?? ""
    @Published var token = Credentials.load()
    @Published var sessions: [Session] = []
    @Published var batches: [Batch] = []
    @Published var events: [Event] = []
    @Published var selected: Batch?
    @Published var problem: String?
    @Published var connected = false
    var pendingEvent: String?
    var deviceToken: String?
    private let transport = URLSession(configuration: .ephemeral, delegate: NoRedirect(), delegateQueue: nil)

    func request(_ path: String, method: String = "GET", body: Data? = nil) async throws -> Data {
        let trimmed = url.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let base = URLComponents(string: trimmed), base.scheme == "https", base.host != nil,
              base.user == nil, base.password == nil, base.query == nil, base.fragment == nil,
              let endpoint = URL(string: trimmed.trimmingCharacters(in: CharacterSet(charactersIn: "/")) +
                                 "/api/v1" + path) else { throw AppError("Gib eine gültige HTTPS-Adresse ein.") }
        var request = URLRequest(url: endpoint, timeoutInterval: 15)
        request.httpMethod = method
        request.httpBody = body
        request.setValue("Bearer " + token, forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        let (data, response) = try await transport.data(for: request)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw AppError("Dispatcher-Anfrage fehlgeschlagen (HTTP \((response as? HTTPURLResponse)?.statusCode ?? 0)).")
        }
        return data
    }

    func fetch<T: Decodable>(_ path: String, as type: T.Type) async throws -> T {
        try JSONDecoder().decode(type, from: await request(path))
    }

    func reload() async throws {
        sessions = try await fetch("/sessions", as: [Session].self)
        batches = try await fetch("/question-batches", as: [Batch].self)
        var timeline: [Event] = []
        repeat {
            let page = try await fetch("/events?cursor=\(timeline.last?.seq ?? 0)", as: [Event].self)
            timeline += page
            if page.count < 100 { break }
        } while true
        events = Array(timeline.reversed())
    }

    func connect() async {
        do {
            try await reload()
            try Credentials.save(token)
            UserDefaults.standard.set(url, forKey: "dispatcherURL")
            connected = true
            if let pendingEvent { await open(pendingEvent) }
            if let deviceToken { await register(deviceToken) }
            #if DEBUG || TELEKLAUS_PERSONAL_CALLS
            Notifications.calls.startIfEnabled()
            await Notifications.calls.registerToken()
            #endif
        } catch { problem = error.localizedDescription }
    }

    func updateMode(_ session: Session) async {
        do {
            let next = session.mode == "autonomous" ? "interactive" : "autonomous"
            _ = try await request("/sessions/\(session.id)/mode", method: "PATCH",
                                  body: JSONEncoder().encode(["mode": next]))
            try await reload()
        } catch { problem = error.localizedDescription }
    }

    func closeSession(_ session: Session) async {
        do {
            _ = try await request("/sessions/\(session.id)/close", method: "POST")
            try await reload()
        } catch { problem = error.localizedDescription }
    }

    func open(_ id: String) async {
        pendingEvent = id
        guard connected, UUID(uuidString: id) != nil else { return }
        do {
            let event = try await fetch("/events/\(id)", as: Event.self)
            try await reload()
            if event.kind == "question" {
                selected = try await fetch("/question-batches/\(event.subject)", as: Batch.self)
            }
            pendingEvent = nil
        } catch { problem = error.localizedDescription }
    }

    func register(_ value: String) async {
        deviceToken = value
        guard connected else { return }
        do {
            _ = try await request("/devices/register", method: "POST",
                                  body: JSONEncoder().encode(["token": value, "environment": apnsEnvironment]))
            UserDefaults.standard.set(Date(), forKey: "alertTokenRegisteredAt")
        } catch { problem = error.localizedDescription }
    }
}

/// APNs environment of this build for the dispatcher: "sandbox" (Debug) or "production" (Release).
let apnsEnvironment: String = {
    let value = Bundle.main.object(forInfoDictionaryKey: "TeleKlausAPSEnvironment") as? String
    return value == "development" ? "sandbox" : "production"
}()

private final class Notifications: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    static let store = Store()
    #if DEBUG || TELEKLAUS_PERSONAL_CALLS
    static let calls = VoiceCalls()
    #endif

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        Task {
            let settings = await UNUserNotificationCenter.current().notificationSettings()
            switch settings.authorizationStatus {
            case .authorized, .provisional, .ephemeral:
                application.registerForRemoteNotifications()
            case .notDetermined, .denied:
                break
            @unknown default:
                break
            }
        }
        #if DEBUG || TELEKLAUS_PERSONAL_CALLS
        Self.calls.clearStaleActivities()
        Self.calls.startIfEnabled()
        #endif
        return true
    }

    func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {
        let value = deviceToken.map { String(format: "%02x", $0) }.joined()
        Task { await Self.store.register(value) }
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification) async -> UNNotificationPresentationOptions {
        [.banner, .sound]
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse) async {
        if let id = response.notification.request.content.userInfo["event_id"] as? String {
            await Self.store.open(id)
        }
    }
}

@main
struct ClaudeRemoteApp: App {
    @UIApplicationDelegateAdaptor(Notifications.self) private var notifications
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            Home(store: Notifications.store)
                .showActiveCall()
            #if DEBUG || TELEKLAUS_PERSONAL_CALLS
                .onChange(of: scenePhase, initial: true) { _, phase in
                    if phase == .active { Notifications.calls.startActivityIfPossible() }
                }
            #endif
        }
    }
}

private extension View {
    @ViewBuilder
    func showActiveCall() -> some View {
        #if DEBUG || TELEKLAUS_PERSONAL_CALLS
        modifier(ActiveCallOverlay(calls: Notifications.calls))
        #else
        self
        #endif
    }
}

@MainActor
private final class Mitteilungsstatus: ObservableObject {
    @Published var notificationsAllowed: Bool?
    @Published var alertRegisteredAt: Date?
    @Published var voipRegisteredAt: Date?
    @Published var microphoneAllowed = false
    @Published var speechAllowed = false

    static var environmentLabel: String {
        apnsEnvironment == "sandbox" ? "Sandbox (Entwicklung)" : "Produktion"
    }

    func refresh() async {
        let settings = await UNUserNotificationCenter.current().notificationSettings()
        notificationsAllowed = switch settings.authorizationStatus {
        case .authorized, .provisional, .ephemeral: true
        default: false
        }
        alertRegisteredAt = UserDefaults.standard.object(forKey: "alertTokenRegisteredAt") as? Date
        voipRegisteredAt = UserDefaults.standard.object(forKey: "voipTokenRegisteredAt") as? Date
        microphoneAllowed = AVAudioApplication.shared.recordPermission == .granted
        speechAllowed = SFSpeechRecognizer.authorizationStatus() == .authorized
    }
}

private struct MitteilungsstatusView: View {
    @StateObject private var status = Mitteilungsstatus()
    @Environment(\.scenePhase) private var scenePhase

    private func statusRow(_ title: String, ok: Bool, detail: String?, warning: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Label(title, systemImage: ok ? "checkmark.circle.fill" : "exclamationmark.triangle.fill")
                .foregroundStyle(ok ? AnyShapeStyle(.green) : AnyShapeStyle(.orange))
            if let detail {
                Text(detail).font(.footnote).foregroundStyle(.secondary)
            }
            if !ok {
                Text(warning).font(.footnote).foregroundStyle(.secondary)
            }
        }
    }

    private var permissionsMissing: Bool {
        status.notificationsAllowed == false || (status.notificationsAllowed != nil && !status.microphoneAllowed)
            || (status.notificationsAllowed != nil && !status.speechAllowed)
    }

    var body: some View {
        List {
            Section {
                statusRow("Mitteilungen erlaubt", ok: status.notificationsAllowed == true,
                          detail: nil,
                          warning: "Erlaube Mitteilungen für TeleKlaus in den iOS-Einstellungen.")
                if let at = status.alertRegisteredAt {
                    statusRow("Anmeldung beim Dispatcher", ok: true,
                              detail: "Zuletzt angemeldet: \(at.formatted(date: .abbreviated, time: .shortened))",
                              warning: "")
                } else {
                    statusRow("Anmeldung beim Dispatcher", ok: false, detail: nil,
                              warning: "Verbinde TeleKlaus neu, dann meldet sich das iPhone von selbst an.")
                }
                #if DEBUG || TELEKLAUS_PERSONAL_CALLS
                if let at = status.voipRegisteredAt {
                    statusRow("Anrufe (VoIP-Token)", ok: true,
                              detail: "Zuletzt angemeldet: \(at.formatted(date: .abbreviated, time: .shortened))",
                              warning: "")
                } else {
                    statusRow("Anrufe (VoIP-Token)", ok: false, detail: nil,
                              warning: "Tippe auf der Startseite auf „Sprachanrufe aktivieren“.")
                }
                statusRow("Mikrofon und Spracherkennung",
                          ok: status.microphoneAllowed && status.speechAllowed, detail: nil,
                          warning: "Erlaube Mikrofon und Spracherkennung für TeleKlaus in den iOS-Einstellungen.")
                LabeledContent("Stimme", value: GermanVoice.voiceDescription)
                #endif
                LabeledContent("Umgebung", value: Mitteilungsstatus.environmentLabel)
            } footer: {
                Text("Zeigt, ob Fragen und Anrufe dieses iPhone erreichen.")
            }
            if permissionsMissing {
                Section {
                    Button("iOS-Einstellungen öffnen") {
                        if let url = URL(string: UIApplication.openSettingsURLString) {
                            UIApplication.shared.open(url)
                        }
                    }
                }
            }
        }
        .navigationTitle("Mitteilungsstatus")
        .task { await status.refresh() }
        .refreshable { await status.refresh() }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { Task { await status.refresh() } }
        }
    }
}

private struct Home: View {
    @ObservedObject var store: Store
    static let buildRevision: String = {
        guard let file = Bundle.main.url(forResource: "BuildRevision", withExtension: "txt"),
              let revision = try? String(contentsOf: file, encoding: .utf8) else { return "" }
        return revision.trimmingCharacters(in: .whitespacesAndNewlines)
    }()

    var body: some View {
        Group {
            if store.connected {
                TabView {
                    NavigationStack { FragenView(store: store) }
                        .tabItem { Label("Fragen", systemImage: "questionmark.bubble") }
                        .badge(store.batches.filter { $0.state == "open" }.count)
                    NavigationStack { JobsView(store: store) }
                        .tabItem { Label("Aufgaben", systemImage: "list.bullet") }
                    NavigationStack { VerlaufView(store: store) }
                        .tabItem { Label("Verlauf", systemImage: "clock") }
                    NavigationStack { EinstellungenView(store: store) }
                        .tabItem { Label("Einstellungen", systemImage: "gearshape") }
                }
            } else {
                NavigationStack { VerbindungView(store: store) }
            }
        }
        .sheet(item: $store.selected) { AnswerSheet(store: store, batch: $0).showActiveCall() }
        .alert("TeleKlaus", isPresented: Binding(
            get: { store.problem != nil }, set: { if !$0 { store.problem = nil } }
        )) {
            Button("OK") { store.problem = nil }
        } message: { Text(store.problem ?? "") }
        .task {
            if !store.url.isEmpty && !store.token.isEmpty { await store.connect() }
        }
    }
}

private struct FragenView: View {
    @ObservedObject var store: Store
    @State private var jobs: [Job] = []

    private var open: [Batch] { store.batches.filter { $0.state == "open" } }
    private var interrupted: [Job] { jobs.filter { $0.isInterrupted } }

    var body: some View {
        List {
            Section("Wartet auf dich") {
                if open.isEmpty && interrupted.isEmpty {
                    Label("Alles erledigt.", systemImage: "checkmark.circle")
                        .foregroundStyle(.secondary)
                } else {
                    ForEach(open) { batch in
                        Button { store.selected = batch } label: {
                            Label(batch.summary, systemImage: "questionmark.bubble.fill")
                        }
                    }
                    ForEach(interrupted) { job in
                        NavigationLink {
                            JobDetailView(store: store, job: job, onChanged: { await load() })
                        } label: {
                            Label("Aufgabe „\(job.project)“ unterbrochen", systemImage: "exclamationmark.triangle")
                                .foregroundStyle(.orange)
                        }
                    }
                }
            }
            Section("Fragen") {
                let answered = store.batches.filter { $0.state != "open" }
                ForEach(open + answered) { batch in
                    Button { store.selected = batch } label: {
                        if batch.state == "open" {
                            Text(batch.summary)
                        } else {
                            LabeledContent(batch.summary, value: "Beantwortet")
                                .foregroundStyle(.secondary)
                        }
                    }
                }
            }
        }
        .navigationTitle("Fragen")
        .task { await load() }
        .refreshable { await load() }
    }

    private func load() async {
        do {
            try await store.reload()
            jobs = try await store.fetch("/jobs", as: [Job].self)
        } catch { store.problem = error.localizedDescription }
    }
}

private struct VerlaufView: View {
    @ObservedObject var store: Store

    var body: some View {
        List {
            ForEach(store.events) { event in
                let project = store.sessions.first { $0.id == event.session }?.project ?? event.session
                LabeledContent {
                    Text(project)
                } label: {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(event.title)
                        if event.kind == "attention", let detail = event.detail, !detail.isEmpty {
                            Text(detail)
                                .font(.footnote)
                                .foregroundStyle(.secondary)
                        }
                        if let at = event.at {
                            Text(Date(timeIntervalSince1970: at), format: .dateTime.day().month().hour().minute())
                                .font(.footnote)
                                .foregroundStyle(.secondary)
                        }
                    }
                }
            }
        }
        .navigationTitle("Verlauf")
        .refreshable {
            do { try await store.reload() } catch { store.problem = error.localizedDescription }
        }
    }
}

private struct EinstellungenView: View {
    @ObservedObject var store: Store
    @AppStorage("callRecipientName") private var callRecipientName = "Robert"

    var body: some View {
        List {
            Section("Verbindung") {
                NavigationLink("Mitteilungsstatus") { MitteilungsstatusView() }
                Button("Mitteilungen aktivieren") {
                    Task {
                        do {
                            if try await UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound, .badge]) {
                                UIApplication.shared.registerForRemoteNotifications()
                            }
                        } catch { store.problem = error.localizedDescription }
                    }
                }
                Button("Verbindung bearbeiten") { store.connected = false }
            }
            #if DEBUG || TELEKLAUS_PERSONAL_CALLS
            Section("Sprachanrufe") {
                TextField("Name für die Begrüßung", text: $callRecipientName)
                    .textContentType(.givenName)
                Button("Sprachanrufe aktivieren") {
                    Task {
                        do { try await Notifications.calls.enable() }
                        catch { store.problem = error.localizedDescription }
                    }
                }
                let voice = GermanVoice.voice
                LabeledContent("Stimme", value: voice.map { "\($0.name) (\(GermanVoice.label($0.quality)))" } ?? "keine")
                if voice?.quality != .premium {
                    Text("Natürlichere Stimme: Einstellungen › Bedienungshilfen › Gesprochene Inhalte › Stimmen › Deutsch, dort eine Premium-Stimme laden.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            }
            #endif
            Section("Sitzungen") {
                ForEach(store.sessions) { session in
                    Menu {
                        let target = session.mode == "autonomous" ? "interactive" : "autonomous"
                        Button(target == "autonomous" ? "Auf Autonom umstellen" : "Auf Interaktiv umstellen") {
                            Task { await store.updateMode(session) }
                        }
                    } label: {
                        LabeledContent(session.project, value: session.mode == "autonomous" ? "Autonom" : "Interaktiv")
                    }
                    .swipeActions(allowsFullSwipe: false) {
                        Button {
                            Task { await store.closeSession(session) }
                        } label: {
                            Label("Ausblenden", systemImage: "eye.slash")
                        }
                        .tint(.gray)
                    }
                }
            }
            if let build = Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String {
                let revision = Home.buildRevision
                Text(revision.isEmpty ? "Build \(build)" : "Build \(build) · \(revision)")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Einstellungen")
        #if DEBUG
        .toolbar {
            if ProcessInfo.processInfo.arguments.contains("-TeleKlausVoiceTest") {
                Button("Sprachtest") {
                    Task {
                        do { try await Notifications.calls.preview() }
                        catch is CancellationError {}
                        catch { store.problem = error.localizedDescription }
                    }
                }
            }
        }
        #endif
        .task { await store.reload() }
    }
}

private struct VerbindungView: View {
    @ObservedObject var store: Store

    var body: some View {
        Form {
            Section("Dispatcher") {
                TextField("HTTPS-Adresse", text: $store.url)
                    .keyboardType(.URL).textInputAutocapitalization(.never).autocorrectionDisabled()
                SecureField("Zugangstoken", text: $store.token)
                Button("Verbinden") { Task { await store.connect() } }
            }
            if let build = Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String {
                let revision = Home.buildRevision
                Text(revision.isEmpty ? "Build \(build)" : "Build \(build) · \(revision)")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Verbindung")
    }
}

private struct Job: Decodable, Identifiable {
    let id: UUID
    let project: String
    let prompt: String
    let state: String
    let summary: String?
    let profile: String?

    var isInterrupted: Bool { state == "interrupted" }

    func restartRequest() -> NewJob {
        NewJob(id: UUID(), project: project, prompt: prompt, profile: profile ?? "lesen")
    }

    var formattedSummary: AttributedString? {
        guard let summary, !summary.isEmpty else { return nil }
        return (try? AttributedString(markdown: summary, options: .init(
            interpretedSyntax: .inlineOnlyPreservingWhitespace
        ))) ?? AttributedString(summary)
    }

    var status: String {
        switch state {
        case "queued": "Wartet"
        case "running": "Läuft"
        case "done": "Fertig"
        case "failed": "Fehlgeschlagen"
        case "interrupted": "Unterbrochen – bitte prüfen"
        case "cancelled": "Abgebrochen"
        default: state
        }
    }
}

private struct NewJob: Encodable {
    let id: UUID
    let project: String
    let prompt: String
    let profile: String
}

private struct JobsView: View {
    let store: Store
    @State private var jobs: [Job] = []
    @State private var creating = false
    @State private var problem: String?

    var body: some View {
        List(jobs) { job in
            NavigationLink {
                JobDetailView(store: store, job: job) { await reload() }
            } label: {
                VStack(alignment: .leading) {
                    if job.isInterrupted {
                        Text(job.project)
                        Label(job.status, systemImage: "exclamationmark.triangle")
                            .font(.subheadline)
                            .foregroundStyle(.orange)
                    } else {
                        LabeledContent(job.project, value: job.status)
                    }
                    Text(job.prompt).lineLimit(2)
                    if let summary = job.formattedSummary {
                        Text(summary).lineLimit(2).foregroundStyle(.secondary)
                    }
                }
            }
        }
        .navigationTitle("Aufgaben")
        .toolbar {
            Button("Neue Aufgabe", systemImage: "plus") { creating = true }
        }
        .task { await reload() }
        .refreshable { await reload() }
        .sheet(isPresented: $creating) {
            NewJobView(store: store) { await reload() }
                .showActiveCall()
        }
        .alert("Aufgaben", isPresented: Binding(
            get: { problem != nil }, set: { if !$0 { problem = nil } }
        )) {
            Button("OK") { problem = nil }
        } message: { Text(problem ?? "") }
    }

    private func reload() async {
        do { jobs = try await store.fetch("/jobs", as: [Job].self) }
        catch { problem = error.localizedDescription }
    }

}

private struct JobDetailView: View {
    @ObservedObject var store: Store
    let job: Job
    var onChanged: () async -> Void = {}
    @State private var cancelling = false
    @State private var restarting = false
    @State private var pendingRestart: NewJob?
    @State private var showRestartDialog = false
    @State private var problem: String?

    var body: some View {
        Form {
            LabeledContent("Projekt", value: job.project)
            LabeledContent("Status", value: job.status)
            Section("Auftrag") { Text(job.prompt) }
            if let summary = job.formattedSummary {
                Section("Ergebnis") { Text(summary) }
            }
            if job.state == "queued" {
                Button("Aufgabe abbrechen", role: .destructive) {
                    Task { await cancel() }
                }
                .disabled(cancelling)
            }
            if job.isInterrupted {
                Button("Erneut starten") { showRestartDialog = true }
                    .disabled(restarting)
            }
        }
        .navigationTitle(job.project)
        .confirmationDialog("Aufgabe erneut starten?", isPresented: $showRestartDialog, titleVisibility: .visible) {
            Button("Erneut starten") { Task { await restart() } }
        } message: {
            Text("TeleKlaus legt eine neue Aufgabe mit demselben Projekt und Auftrag an. Prüfe vorher, welche Änderungen die unterbrochene Aufgabe bereits vorgenommen hat.")
        }
        .alert("Aufgaben", isPresented: Binding(
            get: { problem != nil }, set: { if !$0 { problem = nil } }
        )) {
            Button("OK") { problem = nil }
        } message: { Text(problem ?? "") }
    }

    private func cancel() async {
        cancelling = true
        defer { cancelling = false }
        do {
            _ = try await store.request("/jobs/\(job.id.uuidString)/cancel", method: "POST")
            await onChanged()
        } catch {
            problem = error.localizedDescription
            await onChanged()
        }
    }

    private func restart() async {
        guard !restarting else { return }
        restarting = true
        defer { restarting = false }
        let request = pendingRestart ?? job.restartRequest()
        pendingRestart = request
        do {
            _ = try await store.request("/jobs", method: "POST", body: JSONEncoder().encode(request))
            pendingRestart = nil
            await onChanged()
        } catch {
            problem = error.localizedDescription
        }
    }
}

private struct NewJobView: View {
    @Environment(\.dismiss) private var dismiss
    let store: Store
    var onCreated: () async -> Void = {}
    @State private var projects: [String]?
    @State private var project = ""
    @State private var prompt = ""
    @State private var readOnly = false
    @State private var sending = false
    @State private var pending: NewJob?
    @State private var problem: String?

    var body: some View {
        NavigationStack {
            Form {
                if let projects {
                    if projects.isEmpty {
                        Text("Der Läufer hat noch keine Projekte gemeldet.")
                    } else {
                        Picker("Projekt", selection: $project) {
                            ForEach(projects, id: \.self) { Text($0).tag($0) }
                        }
                        TextField("Auftrag", text: $prompt, axis: .vertical)
                            .lineLimit(3...8)
                        Toggle("Nur lesen", isOn: $readOnly)
                    }
                } else if problem == nil {
                    ProgressView("Projekte werden geladen")
                } else {
                    Button("Erneut laden") { Task { await loadProjects() } }
                }
                if let problem { Text(problem).foregroundStyle(.red) }
            }
            .disabled(sending)
            .navigationTitle("Neue Aufgabe")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Schließen") { dismiss() }.disabled(sending)
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Starten") { Task { await submit() } }
                        .disabled(sending || project.isEmpty || prompt.count > 4000 ||
                                  prompt.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
            }
            .task { await loadProjects() }
        }
    }

    private func loadProjects() async {
        problem = nil
        do {
            let names = try await store.fetch("/projects", as: [String].self)
            project = names.first ?? ""
            projects = names
        } catch { problem = error.localizedDescription }
    }

    private func submit() async {
        sending = true
        defer { sending = false }
        let text = prompt.trimmingCharacters(in: .whitespacesAndNewlines)
        let profile = readOnly ? "lesen" : "bearbeiten"
        let job: NewJob
        if let pending, pending.project == project, pending.prompt == text, pending.profile == profile {
            job = pending
        } else {
            job = NewJob(id: UUID(), project: project, prompt: text, profile: profile)
            pending = job
        }
        do {
            _ = try await store.request("/jobs", method: "POST", body: JSONEncoder().encode(job))
            await onCreated()
            dismiss()
        } catch { problem = error.localizedDescription }
    }
}

private struct AnswerSheet: View {
    @Environment(\.dismiss) private var dismiss
    @ObservedObject var store: Store
    let batch: Batch
    @State private var answers: [AnswerRow]
    @State private var submission: Submission?
    @State private var sending = false
    @State private var error: String?

    init(store: Store, batch: Batch) {
        self.store = store
        self.batch = batch
        _answers = State(initialValue: batch.questions.map { AnswerRow(question_id: $0.id) })
    }

    private var sendDisabled: Bool {
        sending || answers.contains {
            $0.action == "answer" && $0.text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        }
    }

    private func sendButton(_ title: String) -> some View {
        Button(title) { Task { await submit() } }
            .disabled(sendDisabled)
    }

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Text(batch.summary)
                    if batch.state != "open" { Text(batch.state == "pending" ? "Wartet auf Bestätigung" : "Bestätigt") }
                }
                ForEach(answers.indices, id: \.self) { index in
                    Section(batch.questions[index].prompt) {
                        if batch.state == "open" {
                            Picker("Entscheidung", selection: $answers[index].action) {
                                Text("Antworten").tag("answer")
                                Text("Freigeben").tag("approve")
                                Text("Ablehnen").tag("decline")
                            }
                            if answers[index].action == "answer" {
                                TextField("Antwort", text: $answers[index].text)
                            }
                        }
                    }
                    .disabled(submission != nil)
                }
                if batch.state == "open" {
                    sendButton("Entscheidung senden")
                }
                if let error { Text(error).foregroundStyle(.red) }
            }
            .scrollDismissesKeyboard(.interactively)
            .navigationTitle("Fragebatch")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Schließen") { dismiss() }
                }
                if batch.state == "open" {
                    ToolbarItem(placement: .confirmationAction) {
                        sendButton("Senden")
                    }
                }
            }
        }
    }

    private func submit() async {
        guard !sendDisabled else { return }
        sending = true
        defer { sending = false }
        let envelope = submission ?? Submission(id: UUID(), answers: answers)
        submission = envelope
        do {
            _ = try await store.request("/question-batches/\(batch.id)/answers", method: "POST",
                                        body: JSONEncoder().encode(envelope))
        } catch {
            self.error = error.localizedDescription
            return
        }
        do { try await store.reload() } catch { store.problem = error.localizedDescription }
        dismiss()
    }
}

#if DEBUG || TELEKLAUS_PERSONAL_CALLS
private struct ActiveCall {
    let id: UUID
    let startedAt = Date()
    var project: String?
}

private struct ActiveCallOverlay: ViewModifier {
    @ObservedObject var calls: VoiceCalls
    @State private var ending = false
    @State private var endProblem: String?

    func body(content: Content) -> some View {
        content
            .accessibilityHidden(calls.activeCall != nil)
            .overlay {
                if let call = calls.activeCall {
                    ScrollView {
                        VStack(spacing: 20) {
                            Image(systemName: "phone.fill")
                                .font(.largeTitle)
                                .foregroundStyle(.green)
                                .accessibilityHidden(true)
                            Text("Claude").font(.largeTitle).bold()
                            Text(call.project ?? "Verbindung wird aufgebaut …")
                                .foregroundStyle(.secondary)
                            Text(call.startedAt, style: .timer)
                                .monospacedDigit()
                            Button("Auflegen", systemImage: "phone.down.fill") {
                                Task {
                                    ending = true
                                    defer { ending = false }
                                    do { try await calls.endFromApp(call.id) }
                                    catch { endProblem = error.localizedDescription }
                                }
                            }
                            .buttonStyle(.borderedProminent)
                            .tint(.red)
                            .disabled(ending)
                            if let endProblem {
                                Text(endProblem).foregroundStyle(.secondary)
                            }
                        }
                        .multilineTextAlignment(.center)
                        .frame(maxWidth: .infinity)
                        .padding(.horizontal, 24)
                        .padding(.vertical, 48)
                    }
                    .background(Color(uiColor: .systemBackground).ignoresSafeArea())
                    .onChange(of: call.id, initial: true) { _, _ in endProblem = nil }
                }
            }
    }
}

@MainActor
private final class VoiceCalls: NSObject, ObservableObject, PKPushRegistryDelegate, CXProviderDelegate {
    private let provider: CXProvider
    private let callController = CXCallController()
    private let logger = Logger(subsystem: "com.paulmakesstuff.teleklaus", category: "CallActivity")
    @Published private(set) var activeCall: ActiveCall?
    private var activity: Activity<CallActivityAttributes>?
    private var registry: PKPushRegistry?
    private var token: String?
    private var callID: UUID?
    private var content: Task<CallContent, Error>?
    private var connection: Store?
    private var conversation: Task<Void, Never>?
    private var answered = false
    private var voice: GermanVoice?
    private var previewing = false
    private let enabledKey = "voiceCallsEnabled"

    private struct CallContent {
        let project: String
        let batch: Batch?
    }

    override init() {
        let configuration = CXProviderConfiguration()
        configuration.supportedHandleTypes = [.generic]
        configuration.maximumCallGroups = 1
        configuration.maximumCallsPerCallGroup = 1
        configuration.includesCallsInRecents = false
        provider = CXProvider(configuration: configuration)
        super.init()
        provider.setDelegate(self, queue: .main)
    }

    func enable() async throws {
        try await GermanVoice.authorize()
        UserDefaults.standard.set(true, forKey: enabledKey)
        startIfEnabled()
        await registerToken()
    }

    func startIfEnabled() {
        #if !targetEnvironment(simulator)
        guard registry == nil, UserDefaults.standard.bool(forKey: enabledKey) else { return }
        let registry = PKPushRegistry(queue: .main)
        registry.delegate = self
        self.registry = registry
        registry.desiredPushTypes = [.voIP]
        #endif
    }

    func clearStaleActivities() {
        let staleActivities = Activity<CallActivityAttributes>.activities.filter { $0.attributes.callID != activeCall?.id }
        Task {
            for activity in staleActivities {
                await activity.end(nil, dismissalPolicy: .immediate)
            }
        }
    }

    func startActivityIfPossible() {
        guard let call = activeCall, activity == nil, UIApplication.shared.applicationState == .active,
              ActivityAuthorizationInfo().areActivitiesEnabled else { return }
        do {
            activity = try Activity.request(
                attributes: CallActivityAttributes(callID: call.id),
                content: ActivityContent(state: .init(startedAt: call.startedAt), staleDate: nil),
                pushType: nil
            )
        } catch {
            logger.error("Live-Aktivität konnte nicht gestartet werden: \(error.localizedDescription)")
        }
    }

    func endFromApp(_ id: UUID) async throws {
        guard activeCall?.id == id else { return }
        try await callController.request(CXTransaction(action: CXEndCallAction(call: id)))
    }

    func registerToken() async {
        guard let token else { return }
        let connection = Store()
        guard !connection.url.isEmpty, !connection.token.isEmpty else { return }
        do {
            _ = try await connection.request("/devices/register", method: "POST",
                body: JSONEncoder().encode(["token": token, "kind": "voip", "environment": apnsEnvironment]))
            UserDefaults.standard.set(Date(), forKey: "voipTokenRegisteredAt")
        } catch {
            Notifications.store.problem = error.localizedDescription
        }
    }

    // Both delegates are registered on the main queue.
    nonisolated func pushRegistry(_ registry: PKPushRegistry, didUpdate credentials: PKPushCredentials, for type: PKPushType) {
        MainActor.assumeIsolated {
            guard type == .voIP else { return }
            token = credentials.token.map { String(format: "%02x", $0) }.joined()
            Task { await registerToken() }
        }
    }

    nonisolated func pushRegistry(_ registry: PKPushRegistry, didInvalidatePushTokenFor type: PKPushType) {
        MainActor.assumeIsolated {
            if type == .voIP { token = nil }
        }
    }

    nonisolated func pushRegistry(_ registry: PKPushRegistry, didReceiveIncomingPushWith payload: PKPushPayload,
                      for type: PKPushType, completion: @escaping () -> Void) {
        MainActor.assumeIsolated {
            guard type == .voIP else { completion(); return }
            let eventID = (payload.dictionaryPayload["event_id"] as? String).flatMap(UUID.init(uuidString:))
            let incomingID = eventID ?? UUID()
            let update = CXCallUpdate()
            update.remoteHandle = CXHandle(type: .generic, value: "Claude")
            update.localizedCallerName = "Claude"
            update.supportsHolding = false
            update.supportsGrouping = false
            update.supportsUngrouping = false
            update.supportsDTMF = false
            provider.reportNewIncomingCall(with: incomingID, update: update) { error in
                Task { @MainActor in
                    defer { completion() }
                    guard error == nil else { return }
                    guard let eventID, self.callID == nil, !self.previewing else {
                        if self.callID != incomingID {
                            self.provider.reportCall(with: incomingID, endedAt: nil, reason: .failed)
                        }
                        return
                    }
                    self.callID = incomingID
                    let connection = Store()
                    self.connection = connection
                    self.content = Task {
                        do { return try await self.load(eventID, using: connection) }
                        catch {
                            self.finish(incomingID, reason: .failed)
                            throw error
                        }
                    }
                }
            }
        }
    }

    private func load(_ id: UUID, using connection: Store) async throws -> CallContent {
        guard !connection.url.isEmpty, !connection.token.isEmpty else { throw CancellationError() }
        let event = try await connection.fetch("/events/\(id)", as: Event.self)
        guard event.id.lowercased() == id.uuidString.lowercased(),
              UUID(uuidString: event.session) != nil else { throw CancellationError() }
        let session = try await connection.fetch("/sessions/\(event.session)", as: Session.self)
        if event.kind == "attention" { return CallContent(project: session.project, batch: nil) }
        guard event.kind == "question", UUID(uuidString: event.subject) != nil else { throw CancellationError() }
        let batch = try await connection.fetch("/question-batches/\(event.subject)", as: Batch.self)
        guard batch.id == event.subject, batch.session == session.id, batch.state == "open",
              !batch.questions.isEmpty else { throw CancellationError() }
        return CallContent(project: session.project, batch: batch)
    }

    nonisolated func provider(_ provider: CXProvider, perform action: CXAnswerCallAction) {
        MainActor.assumeIsolated {
            guard action.callUUID == callID else { action.fail(); return }
            do {
                #if compiler(>=6.2)
                let bluetoothOption: AVAudioSession.CategoryOptions = .allowBluetoothHFP
                #else
                let bluetoothOption: AVAudioSession.CategoryOptions = .allowBluetooth
                #endif
                try AVAudioSession.sharedInstance().setCategory(.playAndRecord, mode: .voiceChat,
                                                                 options: bluetoothOption)
                answered = true
                activeCall = ActiveCall(id: action.callUUID)
                action.fulfill()
                startActivityIfPossible()
            } catch {
                action.fail()
                finish(action.callUUID, reason: .failed)
            }
        }
    }

    nonisolated func provider(_ provider: CXProvider, didActivate audioSession: AVAudioSession) {
        MainActor.assumeIsolated {
            guard answered, let callID, let connection, let content, conversation == nil else { return }
            let voice = GermanVoice()
            self.voice = voice
            conversation = Task {
                await runConversation(callID, content: content, using: connection, voice: voice)
            }
        }
    }

    nonisolated func provider(_ provider: CXProvider, didDeactivate audioSession: AVAudioSession) {
        MainActor.assumeIsolated {
            if let callID, answered { finish(callID, reason: .failed) }
        }
    }

    nonisolated func provider(_ provider: CXProvider, perform action: CXEndCallAction) {
        MainActor.assumeIsolated {
            if action.callUUID == callID { reset() }
            action.fulfill()
        }
    }

    nonisolated func providerDidReset(_ provider: CXProvider) {
        MainActor.assumeIsolated { reset() }
    }


    private func finish(_ id: UUID, reason: CXCallEndedReason) {
        guard callID == id else { return }
        provider.reportCall(with: id, endedAt: nil, reason: reason)
        reset()
    }

    private func reset() {
        callID = nil
        answered = false
        activeCall = nil
        if let activity {
            self.activity = nil
            Task { await activity.end(nil, dismissalPolicy: .immediate) }
        }
        content?.cancel()
        content = nil
        connection = nil
        conversation?.cancel()
        conversation = nil
        voice?.stop()
        voice = nil
    }

    private func runConversation(_ id: UUID, content: Task<CallContent, Error>,
                                 using connection: Store, voice: GermanVoice) async {
        do {
            let context = try await content.value
            try Task.checkCancellation()
            activeCall?.project = context.project
            if let batch = context.batch {
                try await voice.greet(project: context.project, questionCount: batch.questions.count)
                let answers: [AnswerRow]
                do {
                    answers = try await voice.collect(batch.questions)
                } catch is GermanVoice.UnconfirmedAnswer {
                    try Task.checkCancellation()
                    let notification = UNMutableNotificationContent()
                    notification.title = "Fragen noch offen"
                    notification.body = "Zum Öffnen der Frage tippen."
                    notification.userInfo = ["event_id": id.uuidString.lowercased()]
                    let request = UNNotificationRequest(identifier: "unconfirmed-\(id.uuidString)",
                                                        content: notification, trigger: nil)
                    try await UNUserNotificationCenter.current().add(request)
                    finish(id, reason: .failed)
                    return
                }
                try Task.checkCancellation()
                let submission = Submission(id: UUID(), answers: answers)
                do {
                    _ = try await connection.request("/question-batches/\(batch.id)/answers", method: "POST",
                                                     body: JSONEncoder().encode(submission))
                } catch {
                    try await voice.say("Der Versand konnte nicht bestätigt werden. Prüfe die Frage in TeleKlaus.")
                    throw error
                }
                try await voice.say("Danke, ich gebe das an Claude weiter.")
            } else {
                try await voice.say("Hallo \(GermanVoice.recipientName), Claude wartet im Projekt \(context.project) auf dich. Schau bitte in die Claude-App.")
            }
            finish(id, reason: .remoteEnded)
        } catch {
            finish(id, reason: .failed)
        }
    }

    #if DEBUG
    func preview() async throws {
        guard callID == nil, !previewing else { return }
        previewing = true
        defer { previewing = false }
        try await GermanVoice.authorize()
        let session = AVAudioSession.sharedInstance()
        try session.setCategory(.playAndRecord, mode: .voiceChat, options: [.defaultToSpeaker])
        try session.setActive(true)
        defer { try? session.setActive(false, options: .notifyOthersOnDeactivation) }
        let demo = GermanVoice()
        do {
            try await demo.greet(project: "TeleKlaus", questionCount: 2)
            _ = try await demo.collect([
                Question(id: "demo-color", prompt: "Welche Farbe soll der Hintergrund haben?"),
                Question(id: "demo-size", prompt: "Wie groß soll die Schrift sein?")
            ])
        } catch is GermanVoice.UnconfirmedAnswer {
            return
        }
        try await demo.say("Sprachtest abgeschlossen.")
    }
    #endif
}

@MainActor
private final class GermanVoice {
    private let synthesizer = AVSpeechSynthesizer()
    private let selectedVoice = GermanVoice.voice
    private var hasSpoken = false
    private struct Recognition {
        var text = ""
        var lastChange = ContinuousClock.now
        var final = false
        var error: Error?
    }

    static func authorize() async throws {
        let speech = await withCheckedContinuation { continuation in
            SFSpeechRecognizer.requestAuthorization { continuation.resume(returning: $0) }
        }
        guard speech == .authorized, await AVAudioApplication.requestRecordPermission() else {
            throw AppError("Erlaube Mikrofon und Spracherkennung in den Einstellungen.")
        }
    }

    /// Best installed German voice: Premium before Enhanced before the compact default.
    /// Siri voices are not available to apps. Novelty and Eloquence voices are skipped.
    static var voice: AVSpeechSynthesisVoice? {
        let natural = AVSpeechSynthesisVoice.speechVoices().filter {
            $0.language == "de-DE" && !$0.voiceTraits.contains(.isNoveltyVoice)
                && !$0.identifier.contains("eloquence")
        }
        return natural.max { $0.quality.rawValue < $1.quality.rawValue }
            ?? AVSpeechSynthesisVoice(language: "de-DE")
    }

    static func label(_ quality: AVSpeechSynthesisVoiceQuality) -> String {
        switch quality {
        case .premium: "Premium"
        case .enhanced: "Erweitert"
        default: "Standard"
        }
    }

    static var voiceDescription: String {
        guard let voice else { return "Automatische Systemstimme" }
        return "\(voice.name) (\(label(voice.quality)))"
    }

    func stop() { synthesizer.stopSpeaking(at: .immediate) }

    static var recipientName: String {
        let name = UserDefaults.standard.string(forKey: "callRecipientName")?
            .trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        return name.isEmpty ? "Robert" : name
    }

    func greet(project: String, questionCount: Int) async throws {
        let count = questionCount == 1 ? "eine kurze Frage" : "\(questionCount) kurze Fragen"
        try await say("Hallo \(Self.recipientName), hier ist Claude aus dem Projekt \(project). Ich habe \(count).")
    }

    func say(_ text: String) async throws {
        try Task.checkCancellation()
        let cleaned = text.components(separatedBy: CharacterSet(charactersIn: "`*#")).joined()
        var sentences: [String] = []
        cleaned.enumerateSubstrings(in: cleaned.startIndex..<cleaned.endIndex, options: .bySentences) {
            sentence, _, _, _ in
            if let sentence { sentences.append(sentence) }
        }
        for sentence in sentences.isEmpty ? [cleaned] : sentences {
            let utterance = AVSpeechUtterance(string: sentence)
            utterance.voice = selectedVoice
            utterance.rate = AVSpeechUtteranceDefaultSpeechRate * 0.9
            utterance.postUtteranceDelay = 0.3
            if !hasSpoken {
                utterance.preUtteranceDelay = 0.5
                hasSpoken = true
            }
            synthesizer.speak(utterance)
        }
        defer { stop() }
        repeat {
            try await Task.sleep(for: .milliseconds(50))
        } while synthesizer.isSpeaking
    }

    struct UnconfirmedAnswer: Error {}

    private enum Command { case repeatQuestion, skip }

    private static func command(_ spoken: String) -> Command? {
        let words = spoken.lowercased().split(whereSeparator: { !$0.isLetter }).joined(separator: " ")
        switch words {
        case "wiederhol bitte", "wiederhole bitte", "noch mal", "nochmal": return .repeatQuestion
        case "überspringen", "weiß ich nicht", "weiss ich nicht": return .skip
        default: return nil
        }
    }

    func collect(_ questions: [Question]) async throws -> [AnswerRow] {
        var answers: [AnswerRow] = []
        var skipped = false
        questionLoop: for (index, question) in questions.enumerated() {
            let transition: String
            if questions.count == 1 { transition = "" }
            else if index == 0 { transition = "Erste Frage: " }
            else if index == questions.count - 1 { transition = "Und zum Schluss: " }
            else { transition = "Nächste Frage: " }
            var attempt = 0
            answerLoop: while attempt < 2 {
                try await say(transition + question.prompt)
                let text = try await listen()
                switch Self.command(text) {
                case .repeatQuestion: continue answerLoop
                case .skip:
                    skipped = true
                    continue questionLoop
                case nil: break
                }
                let confirmations = [
                    "Alles klar, also \(text). Passt das?",
                    "Ich habe \(text) verstanden. Richtig?",
                    "\(text), stimmt das so?"
                ]
                try await say(confirmations.randomElement() ?? confirmations[0])
                var confirmed: Bool?
                for clarification in 0..<2 {
                    if clarification > 0 { try await say("Sag bitte Ja oder Nein.") }
                    let reply = try await listen()
                    switch Self.command(reply) {
                    case .repeatQuestion: continue answerLoop
                    case .skip:
                        skipped = true
                        continue questionLoop
                    case nil: break
                    }
                    confirmed = Self.confirmation(reply)
                    if confirmed != nil { break }
                }
                if confirmed == true {
                    answers.append(AnswerRow(question_id: question.id, text: text))
                    break
                }
                attempt += 1
                if attempt < 2 {
                    try await say("Bitte wiederhole deine Antwort.")
                } else {
                    try await say("Ich lasse die Fragen offen, du kannst sie in der App beantworten.")
                    throw UnconfirmedAnswer()
                }
            }
        }
        if skipped {
            try await say("Ich lasse die Fragen offen, du kannst sie in der App beantworten.")
            throw UnconfirmedAnswer()
        }
        return answers
    }

    /// true for yes, false for no, nil if unclear. Any negative word wins ("stimmt nicht").
    static func confirmation(_ spoken: String) -> Bool? {
        let words = spoken.lowercased().split(whereSeparator: { !$0.isLetter }).map(String.init)
        if words.contains(where: { ["nein", "nee", "nicht", "falsch"].contains($0) }) { return false }
        if let first = words.first,
           ["ja", "jawohl", "genau", "richtig", "stimmt", "jo", "jep", "yes"].contains(first) { return true }
        return nil
    }

    private func listen() async throws -> String {
        try Task.checkCancellation()
        guard SFSpeechRecognizer.authorizationStatus() == .authorized,
              AVAudioApplication.shared.recordPermission == .granted,
              let recognizer = SFSpeechRecognizer(locale: Locale(identifier: "de-DE")),
              recognizer.isAvailable else { throw AppError("Spracherkennung ist nicht verfügbar.") }

        let request = SFSpeechAudioBufferRecognitionRequest()
        request.requiresOnDeviceRecognition = recognizer.supportsOnDeviceRecognition
        request.shouldReportPartialResults = true
        let engine = AVAudioEngine()
        let input = engine.inputNode
        let format = input.outputFormat(forBus: 0)
        guard format.channelCount > 0, format.sampleRate > 0 else {
            throw AppError("Kein Mikrofon verfügbar.")
        }
        var recognition = Recognition()
        let task = recognizer.recognitionTask(with: request) { result, error in
            let text = result?.bestTranscription.formattedString
            let final = result?.isFinal ?? false
            Task { @MainActor in
                if let text, text != recognition.text {
                    recognition.text = text
                    recognition.lastChange = .now
                }
                recognition.final = final
                recognition.error = error
            }
        }
        input.installTap(onBus: 0, bufferSize: 1024, format: format) { buffer, _ in request.append(buffer) }
        defer {
            input.removeTap(onBus: 0)
            engine.stop()
            request.endAudio()
            task.cancel()
        }
        try engine.start()

        let deadline = ContinuousClock.now.advanced(by: .seconds(30))
        while ContinuousClock.now < deadline, !recognition.final {
            if let error = recognition.error { throw error }
            if !recognition.text.isEmpty, recognition.lastChange.duration(to: .now) >= .seconds(2) { break }
            try await Task.sleep(for: .milliseconds(100))
        }
        try Task.checkCancellation()
        let text = recognition.text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty else { throw AppError("Keine Antwort erkannt.") }
        return text
    }
}
#endif
