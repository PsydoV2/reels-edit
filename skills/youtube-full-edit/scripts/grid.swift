import AppKit
// grid <out.jpg> <cols> <tileW> files...
let a = CommandLine.arguments, cols = Int(a[2])!, tw = Double(a[3])!, th = tw * 9 / 16
let files = Array(a.dropFirst(4)); let rows = (files.count + cols - 1) / cols
let img = NSImage(size: NSSize(width: tw * Double(cols), height: th * Double(rows)))
img.lockFocus(); NSColor.black.setFill(); NSRect(origin: .zero, size: img.size).fill()
for (i, f) in files.enumerated() { guard let im = NSImage(contentsOfFile: f) else { continue }
  let r = i / cols, c = i % cols
  im.draw(in: NSRect(x: Double(c) * tw, y: th * Double(rows - 1 - r), width: tw, height: th))
  (URL(fileURLWithPath: f).deletingPathExtension().lastPathComponent as NSString).draw(at: NSPoint(x: Double(c) * tw + 6, y: th * Double(rows - 1 - r) + th - 22), withAttributes: [.font: NSFont.boldSystemFont(ofSize: 15), .foregroundColor: NSColor.yellow, .backgroundColor: NSColor.black]) }
img.unlockFocus()
try! NSBitmapImageRep(data: img.tiffRepresentation!)!.representation(using: .jpeg, properties: [.compressionFactor: 0.8])!.write(to: URL(fileURLWithPath: a[1]))
