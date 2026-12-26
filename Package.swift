// swift-tools-version: 5.10
import PackageDescription

let package = Package(
  name: "entgeist",
  platforms: [.macOS("15.1")],
  products: [.executable(name: "entgeist", targets: ["entgeist"])],
  targets: [
    .target(name: "UAF", cSettings: [.unsafeFlags(["-fobjc-arc"])]),
    .executableTarget(name: "entgeist", dependencies: ["UAF"]),
  ]
)
