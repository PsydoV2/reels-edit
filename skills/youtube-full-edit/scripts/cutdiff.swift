import AVFoundation
import CoreImage
// cutdiff <src> <edl.json> -> per cut: mean abs luma difference (0-255) between the frames either side, center region
let asset = AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let edl = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as! [String: Any]
let segs = edl["segments"] as! [[Int]]
let FR = 1001.0 / 30000.0
let gen = AVAssetImageGenerator(asset: asset)
gen.maximumSize = CGSize(width: 128, height: 72)
gen.requestedTimeToleranceBefore = .zero; gen.requestedTimeToleranceAfter = .zero
func luma(_ t: Double) -> [Double] {
  let cg = try! gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 30000), actualTime: nil)
  let w = cg.width, h = cg.height
  var px = [UInt8](repeating: 0, count: w * h * 4)
  let ctx = CGContext(data: &px, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
  ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
  var out = [Double]()
  for y in Int(Double(h) * 0.08)..<Int(Double(h) * 0.55) { for x in Int(Double(w) * 0.36)..<Int(Double(w) * 0.66) {
    let i = (y * w + x) * 4
    let r: Double = Double(px[i]), g: Double = Double(px[i+1]), b: Double = Double(px[i+2])
    out.append(0.299 * r + 0.587 * g + 0.114 * b) } }
  return out
}
var res = [Double]()
for k in 1..<segs.count {
  let a = luma(Double(segs[k-1][1] - 1) * FR), b = luma(Double(segs[k][0]) * FR + 0.001)
  var sum: Double = 0
  for i in 0..<a.count { sum += abs(a[i] - b[i]) }
  res.append(sum / Double(a.count))
}
print(res.map { String(format: "%.2f", $0) }.joined(separator: ","))
