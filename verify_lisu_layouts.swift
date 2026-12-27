import Carbon
import CoreServices
import Foundation

// Native verification for the generated .keylayout files.
// Reads the compiled 'uchr' data from the installed input sources and runs
// UCKeyTranslate on the same tables macOS uses for real key presses.

struct Case {
    let keyCode: UInt16
    let shift: Bool
    let expected: String
    let label: String
}

var expectedCases: [String: [Case]] = [
    "Lisu Unicode (Basic)": [
        Case(keyCode: 0, shift: false, expected: "\u{A4EE}", label: "A -> ꓮ"),
        Case(keyCode: 0, shift: true, expected: "\u{A4EF}", label: "Shift+A -> ꓯ"),
        Case(keyCode: 13, shift: false, expected: "\u{A4EA}", label: "W -> ꓪ"),
        Case(keyCode: 13, shift: true, expected: "\u{A4F9}\u{A4FC}", label: "Shift+W -> ꓹꓼ"),
        Case(keyCode: 12, shift: false, expected: "Q", label: "Q -> Q"),
        Case(keyCode: 24, shift: false, expected: "\u{A4FF}", label: "= -> ꓿"),
        Case(keyCode: 43, shift: true, expected: "<", label: "Shift+, -> <"),
        Case(keyCode: 9, shift: false, expected: "\u{A4E6}", label: "V -> ꓦ"),
        Case(keyCode: 49, shift: false, expected: " ", label: "Space"),
        Case(keyCode: 49, shift: true, expected: " ", label: "Shift+Space"),
        Case(keyCode: 51, shift: false, expected: "\u{0008}", label: "Delete (Backspace)"),
        Case(keyCode: 51, shift: true, expected: "\u{0008}", label: "Shift+Delete (Backspace)"),
        Case(keyCode: 117, shift: false, expected: "\u{007F}", label: "Forward Delete"),
        Case(keyCode: 117, shift: true, expected: "\u{007F}", label: "Shift+Forward Delete"),
        Case(keyCode: 53, shift: false, expected: "\u{001B}", label: "Escape"),
        Case(keyCode: 123, shift: false, expected: "\u{001C}", label: "Left Arrow"),
        Case(keyCode: 124, shift: false, expected: "\u{001D}", label: "Right Arrow"),
        Case(keyCode: 125, shift: false, expected: "\u{001F}", label: "Down Arrow"),
        Case(keyCode: 126, shift: false, expected: "\u{001E}", label: "Up Arrow"),
    ],
]

func translate(_ layout: UnsafePointer<UCKeyboardLayout>, code: UInt16, shift: Bool) -> String? {
    var deadKeyState: UInt32 = 0
    var actualLength: Int = 0
    var chars = [UInt16](repeating: 0, count: 8)
    let status = UCKeyTranslate(
        layout,
        code,
        UInt16(kUCKeyActionDown),
        shift ? 2 : 0, // (shiftKey >> 8) & 0xFF; shiftKey = 0x0200
        UInt32(LMGetKbdLast()),
        OptionBits(kUCKeyTranslateNoDeadKeysBit),
        &deadKeyState,
        8,
        &actualLength,
        &chars
    )
    guard status == noErr else { return nil }
    return String(utf16CodeUnits: chars, count: Int(actualLength))
}

// Register the installed files for this session (normally done at login).
let layoutDir = FileManager.default.homeDirectoryForCurrentUser
    .appendingPathComponent("Library/Keyboard Layouts")
for name in ["LisuUnicodeBasic.keylayout"] {
    let url = layoutDir.appendingPathComponent(name) as CFURL
    let status = TISRegisterInputSource(url)
    print("TISRegisterInputSource(\(name)): \(status)")
}

guard let sources = TISCreateInputSourceList(nil, true)?.takeRetainedValue() as? [TISInputSource] else {
    fatalError("cannot list input sources")
}

var failures = 0
var checked = 0
for source in sources {
    guard let namePtr = TISGetInputSourceProperty(source, kTISPropertyLocalizedName) else { continue }
    let name = Unmanaged<CFString>.fromOpaque(namePtr).takeUnretainedValue() as String
    guard let cases = expectedCases[name] else { continue }
    guard let dataPtr = TISGetInputSourceProperty(source, kTISPropertyUnicodeKeyLayoutData) else {
        print("FAIL \(name): no uchr data")
        failures += 1
        continue
    }
    let data = Unmanaged<CFData>.fromOpaque(dataPtr).takeUnretainedValue() as Data
    print("Found input source: \(name)")
    for testCase in cases {
        let actual = data.withUnsafeBytes { raw -> String? in
            guard let base = raw.baseAddress else { return nil }
            return translate(base.assumingMemoryBound(to: UCKeyboardLayout.self),
                             code: testCase.keyCode, shift: testCase.shift)
        }
        checked += 1
        if actual == testCase.expected {
            print("  ok   \(testCase.label)")
        } else {
            print("  FAIL \(testCase.label): expected \(testCase.expected.debugDescription), got \(actual.debugDescription)")
            failures += 1
        }
    }
    expectedCases.removeValue(forKey: name)
}

for name in expectedCases.keys {
    print("FAIL input source not registered: \(name) (log out and back in, then retry)")
    failures += 1
}
print("Verified \(checked - failures)/\(checked) key translations; \(failures) failure(s)")
exit(failures == 0 ? 0 : 1)
