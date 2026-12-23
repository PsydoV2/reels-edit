// face: prints the largest face rectangle in each image, in 1920x1080 px (top-left origin). Used by faces.py.
import Vision
import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let img = NSImage(contentsOfFile: p), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print(p, "noimg"); continue }
  let r = VNDetectFaceRectanglesRequest()
  try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([r])
  var out = (p as NSString).lastPathComponent
  if let f = (r.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
    let b = f.boundingBox
    let x = b.minX * 1920, y = (1 - b.maxY) * 1080, w = b.width * 1920, h = b.height * 1080
    out += String(format: " x=%.0f y=%.0f w=%.0f h=%.0f cx=%.0f cy=%.0f", x, y, w, h, x + w / 2, y + h / 2)
  }
  print(out)
}
