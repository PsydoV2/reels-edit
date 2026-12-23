import AppKit
// vgrid <out.jpg> <cols> <tileW> files...   (9:16 tiles for reel snapshots)
// Labels each tile with its file name (the snapshot time) and draws the platform safe zones in red:
// top 270 px (status bar, Reels tabs), bottom 330 px (handle, caption, audio), right rail x > 890 from y 1150, and the
// side strips outside x 100-980 (an iPhone shows only x 52-1028). See reels-shared/docs/safe-area.md.
let a = CommandLine.arguments, cols = Int(a[2])!, tw = Double(a[3])!, th = tw * 16 / 9, k = tw / 1080
let files = Array(a.dropFirst(4)); let rows = (files.count + cols - 1) / cols
let img = NSImage(size: NSSize(width: tw * Double(cols), height: th * Double(rows)))
img.lockFocus(); NSColor.black.setFill(); NSRect(origin: .zero, size: img.size).fill()
for (i, f) in files.enumerated() { guard let im = NSImage(contentsOfFile: f) else { continue }
  let r = i / cols, c = i % cols, x0 = Double(c) * tw, y0 = th * Double(rows - 1 - r)
  im.draw(in: NSRect(x: x0, y: y0, width: tw, height: th))
  NSColor(red: 1, green: 0.15, blue: 0.15, alpha: 0.8).setStroke()
  for rect in [NSRect(x: x0, y: y0 + th - 270 * k, width: tw, height: 270 * k), NSRect(x: x0, y: y0, width: tw, height: 330 * k),
               NSRect(x: x0 + 890 * k, y: y0 + 330 * k, width: 190 * k, height: 440 * k),
               NSRect(x: x0, y: y0, width: 100 * k, height: th), NSRect(x: x0 + 980 * k, y: y0, width: 100 * k, height: th)] {
    let p = NSBezierPath(rect: rect.insetBy(dx: 1, dy: 1)); p.lineWidth = 1; p.setLineDash([4, 4], count: 2, phase: 0); p.stroke() }
  (URL(fileURLWithPath: f).deletingPathExtension().lastPathComponent as NSString).draw(at: NSPoint(x: x0 + 6, y: y0 + th - 22), withAttributes: [.font: NSFont.boldSystemFont(ofSize: 15), .foregroundColor: NSColor.yellow, .backgroundColor: NSColor.black]) }
img.unlockFocus()
try! NSBitmapImageRep(data: img.tiffRepresentation!)!.representation(using: .jpeg, properties: [.compressionFactor: 0.8])!.write(to: URL(fileURLWithPath: a[1]))
