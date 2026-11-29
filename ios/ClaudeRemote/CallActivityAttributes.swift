import ActivityKit
import Foundation

struct CallActivityAttributes: ActivityAttributes {
    struct ContentState: Codable, Hashable {
        let startedAt: Date
    }

    let callID: UUID
}
