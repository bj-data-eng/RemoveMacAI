import SwiftUI

/// What RemoveMacAI does by itself: putting settings back after a macOS
/// update, and the Sunday clean-up.
struct MaintenanceView: View {
  @Environment(AppModel.self) private var model
  @State private var state = Maintenance.State()
  @State private var busy = false
  @State private var problem: String?
  @State private var cleanable: Int64 = 0

  init(busy: Bool = false, problem: String? = nil) {
    _busy = State(initialValue: busy)
    _problem = State(initialValue: problem)
  }

  var body: some View {
    Form {
      Section {
        Toggle("Put settings back after macOS updates", isOn: Binding(
          get: { state.watch },
          set: { on in change { Maintenance.setWatch(on) } }))
          .disabled(busy)
        Text("At login, RemoveMacAI can reapply settings an update reset. Profile changes still need your approval.")
          .font(.caption).foregroundStyle(.secondary)
          .fixedSize(horizontal: false, vertical: true)
      }
      Section {
        Toggle("Clean up every Sunday", isOn: Binding(
          get: { !state.weeklyClean.isEmpty },
          set: { on in change { Maintenance.setWeeklyClean(on ? Maintenance.cleanable : []) } }))
          .disabled(busy)
        Text("The clean-up moves Xcode build data and device support, iPhone and iPad updates, and old macOS installers to the Trash. It never asks for your password.")
          .font(.caption).foregroundStyle(.secondary)
          .fixedSize(horizontal: false, vertical: true)
        if cleanable >= 500_000_000 {
          Text("This Mac has \(Term.size(cleanable)) of those files right now.").font(.callout.weight(.medium))
        }
      }
      if let problem {
        Section { Text(problem).foregroundStyle(AppStyle.warning).textSelection(.enabled) }
      }
    }
    .pageForm("Maintenance")
    .navigationTitle("Maintenance")
    .onChange(of: model.maintenance, initial: true) { state = model.maintenance }
    .task {
      guard !SampleMode.active else { return }
      cleanable = await Task.detached { Maintenance.sweepable(Maintenance.cleanable).reduce(0) { $0 + $1.bytes } }.value
    }
  }

  func change(_ body: @escaping @Sendable () -> String?) {
    guard !SampleMode.active else { return }
    busy = true
    Task.detached {
      let error = body()
      await MainActor.run {
        busy = false
        problem = error.map(localizedMessage)
        state = Maintenance.load()
        model.cachedMaintenance = state
      }
    }
  }
}
