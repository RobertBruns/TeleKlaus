import ActivityKit
import SwiftUI
import WidgetKit

@main
struct CallActivityWidget: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: CallActivityAttributes.self) { context in
            HStack(spacing: 14) {
                Image(systemName: "phone.fill")
                    .font(.title2)
                    .foregroundStyle(.green)
                    .accessibilityHidden(true)
                VStack(alignment: .leading) {
                    Text("TeleKlaus-Anruf").font(.headline)
                    Text("Claude").foregroundStyle(.secondary)
                }
                Spacer()
                Text(context.state.startedAt, style: .timer)
                    .monospacedDigit()
                    .multilineTextAlignment(.trailing)
            }
            .padding()
        } dynamicIsland: { context in
            DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    Label("Claude", systemImage: "phone.fill")
                        .foregroundStyle(.green)
                }
                DynamicIslandExpandedRegion(.trailing) {
                    Text(context.state.startedAt, style: .timer)
                        .monospacedDigit()
                        .multilineTextAlignment(.trailing)
                }
            } compactLeading: {
                Image(systemName: "phone.fill").foregroundStyle(.green)
                    .accessibilityLabel("TeleKlaus-Anruf")
            } compactTrailing: {
                Text(context.state.startedAt, style: .timer)
                    .monospacedDigit()
                    .multilineTextAlignment(.trailing)
                    .frame(maxWidth: 52)
            } minimal: {
                Image(systemName: "phone.fill").foregroundStyle(.green)
                    .accessibilityLabel("TeleKlaus-Anruf")
            }
        }
    }
}
