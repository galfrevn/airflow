@testable import AirflowUI
import Foundation
import Testing

@Test func theRoutinesFileFollowsTheNewestNameThatHasOne() throws {
    let home = FileManager.default.temporaryDirectory.appending(path: "airflow-routines-\(UUID().uuidString)")
    defer { try? FileManager.default.removeItem(at: home) }

    for folder in ["che", "Freefall", "Airflow"] {
        let support = home.appending(path: "Library/Application Support/\(folder)")
        try FileManager.default.createDirectory(at: support, withIntermediateDirectories: true)
        try Data("{}".utf8).write(to: support.appending(path: "routines.json"))

        #expect(RoutineStore.location(environment: [:], home: home).path.hasSuffix("/\(folder)/routines.json"))
    }
}

@Test func theRoutinesVariableFollowsTheNewestNameThatSetsIt() {
    let home = URL(filePath: "/home")
    var environment = ["CHE_ROUTINES": "/old.json"]
    #expect(RoutineStore.location(environment: environment, home: home).path == "/old.json")

    environment["FREEFALL_ROUTINES"] = "/middle.json"
    #expect(RoutineStore.location(environment: environment, home: home).path == "/middle.json")

    environment["AIRFLOW_ROUTINES"] = "/new.json"
    #expect(RoutineStore.location(environment: environment, home: home).path == "/new.json")
}
