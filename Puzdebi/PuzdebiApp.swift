import SwiftUI
import UIKit
import WebKit

@main
struct PuzdebiApp: App {
    var body: some Scene {
        WindowGroup { GameWebView() }
    }
}

/// Device vibration for the web game.
/// iOS `WKWebView` does not implement `navigator.vibrate()`, so the page posts to the
/// `haptic` script-message handler and this bridge plays the matching native feedback.
final class HapticBridge: NSObject, WKScriptMessageHandler {
    static let handlerName = "haptic"

    private let light = UIImpactFeedbackGenerator(style: .light)
    private let medium = UIImpactFeedbackGenerator(style: .medium)
    private let heavy = UIImpactFeedbackGenerator(style: .heavy)
    private let notification = UINotificationFeedbackGenerator()

    func userContentController(_ userContentController: WKUserContentController,
                               didReceive message: WKScriptMessage) {
        guard message.name == Self.handlerName else { return }
        let kind = (message.body as? String)?.lowercased() ?? "light"
        switch kind {
        case "success":
            notification.prepare()
            notification.notificationOccurred(.success)
        case "error", "warning":
            notification.prepare()
            notification.notificationOccurred(.error)
        case "heavy":
            heavy.prepare()
            heavy.impactOccurred()
        case "medium":
            medium.prepare()
            medium.impactOccurred()
        default:
            light.prepare()
            light.impactOccurred()
        }
    }
}

struct GameWebView: UIViewRepresentable {
    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        config.allowsInlineMediaPlayback = true
        // Audio still starts from the game's own user gesture; no forced autoplay.
        // Vibration: the page calls window.webkit.messageHandlers.haptic.postMessage(kind).
        config.userContentController.add(context.coordinator.haptics, name: HapticBridge.handlerName)
        let view = WKWebView(frame: .zero, configuration: config)
        view.isOpaque = false
        view.backgroundColor = UIColor(red: 0.90, green: 0.97, blue: 1, alpha: 1)
        view.scrollView.backgroundColor = view.backgroundColor
        view.scrollView.contentInsetAdjustmentBehavior = .never
        view.scrollView.bounces = false
        view.navigationDelegate = context.coordinator
        if let url = Bundle.main.url(forResource: "index", withExtension: "html", subdirectory: "www") {
            view.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        } else {
            view.loadHTMLString("<h1>Game resources missing</h1>", baseURL: nil)
        }
        return view
    }
    func updateUIView(_ uiView: WKWebView, context: Context) {}
    func makeCoordinator() -> Coordinator { Coordinator() }
    final class Coordinator: NSObject, WKNavigationDelegate {
        /// Kept here so the script-message handler outlives makeUIView.
        let haptics = HapticBridge()

        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            // Bundled game only. Do not let unexpected links navigate the game web view.
            let url = action.request.url
            decisionHandler(url?.isFileURL == true || url?.absoluteString == "about:blank" ? .allow : .cancel)
        }
    }
}
