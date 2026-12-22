import Foundation

/// The names this product has had, newest first. What an older one left is only read, never moved or copied.
package enum ProductName: String, CaseIterable, Sendable {
    case airflow = "Airflow"
    case freefall = "Freefall"
    case che

    /// The service its keys are saved under in the login keychain.
    package var keychainService: String { rawValue.lowercased() }

    /// What its environment variables start with.
    package var environmentPrefix: String { rawValue.uppercased() + "_" }

    /// The folder its user files are in.
    package func support(_ home: URL) -> URL {
        home.appending(path: "Library/Application Support/\(rawValue)")
    }

    /// The newest name's value for a variable, even an empty one, or nil when no name sets it.
    package static func variable(_ name: String, in environment: [String: String]) -> String? {
        allCases.lazy.compactMap { environment[$0.environmentPrefix + name] }.first
    }

    /// Airflow's own file, or the newest one an earlier install left when Airflow has none.
    package static func userFile(_ name: String, home: URL) -> URL {
        let files = allCases.map { $0.support(home).appending(path: name) }
        let existing = files.first { FileManager.default.fileExists(atPath: $0.path) }

        return existing ?? airflow.support(home).appending(path: name)
    }
}
