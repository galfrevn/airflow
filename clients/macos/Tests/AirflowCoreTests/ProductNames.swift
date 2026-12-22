import AirflowCore
import Foundation
import Testing

private let earlierPrefixes = ["FREEFALL_", "CHE_"]

private func withHome(_ body: (URL) throws -> Void) throws {
    let home = FileManager.default.temporaryDirectory.appending(path: "airflow-names-\(UUID().uuidString)")
    defer { try? FileManager.default.removeItem(at: home) }

    try body(home)
}

private func leave(_ name: String, in folder: String, home: URL) throws {
    let support = home.appending(path: "Library/Application Support/\(folder)")
    try FileManager.default.createDirectory(at: support, withIntermediateDirectories: true)
    try Data("{}".utf8).write(to: support.appending(path: name))
}

@Test func theNewestNameThatHasAUserFileWins() throws {
    try withHome { home in
        for folder in ["che", "Freefall", "Airflow"] {
            try leave("me.yaml", in: folder, home: home)
            try leave("app-notes.json", in: folder, home: home)

            #expect(CoreLocator.profile(home).path.hasSuffix("/\(folder)/me.yaml"))
            #expect(CoreLocator.notes(home).path.hasSuffix("/\(folder)/app-notes.json"))
        }
    }
}

@Test func aFreefallProfileReachesEveryGenerationOfTheChild() throws {
    try withHome { home in
        try leave("me.yaml", in: "Freefall", home: home)

        let child = CoreLocator.childEnvironment([:], home: home)

        #expect(child["AIRFLOW_ME"]?.hasSuffix("/Freefall/me.yaml") == true)
        #expect(child["FREEFALL_ME"] == child["AIRFLOW_ME"])
        #expect(child["CHE_ME"] == child["AIRFLOW_ME"])
    }
}

@Test func freefallAliasesComeAfterAirflowAndBeforeChe() {
    let environment = [
        "AIRFLOW_CORE_DIR": "/new", "FREEFALL_CORE_DIR": "/middle",
        "FREEFALL_CORE_PYTHON": "/middle/python", "CHE_CORE_PYTHON": "/old/python",
        "AIRFLOW_ME": "", "FREEFALL_ME": "/middle/me.yaml",
        "CHE_SETUP_URL": "https://setup.example.test",
    ]

    let variables = CoreLocator.normalized(environment)

    #expect(variables["AIRFLOW_CORE_DIR"] == "/new")
    #expect(variables["AIRFLOW_CORE_PYTHON"] == "/middle/python")
    #expect(variables["AIRFLOW_ME"] == "")
    #expect(variables["AIRFLOW_SETUP_URL"] == "https://setup.example.test")
}

@Test func childEnvironmentStripsEveryEarlierPrefix() {
    let names = ["BRAIN", "PLANNER", "MODEL", "BASE_URL", "ESCALATION_MODEL", "LOOK_MODEL", "TRACE", "SETTINGS",
                 "CLOUD", "LOOK", "ROUTING", "LATENCY_ROUTING", "LOG", "LESSONS"]
    let inherited = earlierPrefixes.flatMap { prefix in names.map { prefix + $0 } }
    let environment = Dictionary(uniqueKeysWithValues: inherited.map { ($0, "on") })

    let child = CoreLocator.childEnvironment(environment, home: URL(filePath: "/home"))

    #expect(inherited.allSatisfy { child[$0] == nil })
}

@Test func childEnvironmentKeepsAnExplicitOffUnderTheFreefallPrefix() {
    let child = CoreLocator.childEnvironment(["FREEFALL_CLOUD": "off", "FREEFALL_LOOK": "0"],
                                             home: URL(filePath: "/home"))

    #expect(child["FREEFALL_CLOUD"] == "off")
    #expect(child["FREEFALL_LOOK"] == "0")
}

@Test func anInstalledFreefallRuntimeIsNeverLaunched() {
    #expect(throws: CoreLocator.LookupError.self) {
        try CoreLocator.locateProduction(environment: [:], home: URL(filePath: "/home")) {
            $0.executable.path.contains("/Freefall/")
        }
    }
}
