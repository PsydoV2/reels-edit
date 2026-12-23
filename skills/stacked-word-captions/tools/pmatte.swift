// pmatte <in.mp4> <out.raw> [--fast] [--smooth 0.35] [--size WxH] [--from S --dur D]
// A mask of the person for every frame (255 = the person), so words can pass BEHIND the head. Apple Vision, on this Mac.
// --smooth blends each mask with the one before (0 = none). Output: raw 8-bit grey frames of --size, one after another.
import AVFoundation
import CoreImage
import Vision

setvbuf(stdout, nil, _IONBF, 0)
let a = CommandLine.arguments
guard a.count >= 3 else { print("usage: pmatte <in.mp4> <out.raw> [--fast] [--smooth 0.35] [--size WxH]"); exit(1) }
func opt(_ k: String) -> String? { if let i = a.firstIndex(of: k), i + 1 < a.count { return a[i + 1] }; return nil }
let fast = a.contains("--fast")
let smooth = Float(opt("--smooth") ?? "0.35")!
let WH = (opt("--size") ?? "1080x1920").split(separator: "x").map { Int($0)! }
let W = WH[0], H = WH[1]

let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let track = try! await asset.loadTracks(withMediaType: .video).first!
let fps = try! await track.load(.nominalFrameRate)
let dur = try! await asset.load(.duration)
let reader = try! AVAssetReader(asset: asset)
if let f = opt("--from"), let d = opt("--dur") {
  reader.timeRange = CMTimeRange(start: CMTime(seconds: Double(f)!, preferredTimescale: 30000), duration: CMTime(seconds: Double(d)!, preferredTimescale: 30000))
}
let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
out.alwaysCopiesSampleData = false
reader.add(out)

// raw 8-bit frames, no video encoder: Apple's hardware encoder hangs when several apps use it at once
FileManager.default.createFile(atPath: a[2], contents: nil)
let fh = FileHandle(forWritingAtPath: a[2])!
reader.startReading()

let ctx = CIContext(options: [.workingColorSpace: NSNull()])
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = fast ? .balanced : .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
var prev: [Float]? = nil
var gray = [UInt8](repeating: 0, count: W * H)
var n = 0
let total = Int((reader.timeRange.duration.isValid && reader.timeRange.duration.seconds < dur.seconds ? reader.timeRange.duration.seconds : dur.seconds) * Double(fps))

while let sb = out.copyNextSampleBuffer(), let px = CMSampleBufferGetImageBuffer(sb) {
  try! VNImageRequestHandler(cvPixelBuffer: px, options: [:]).perform([req])
  guard let mask = req.results?.first?.pixelBuffer else { continue }
  var m = CIImage(cvPixelBuffer: mask)
  m = m.transformed(by: CGAffineTransform(scaleX: CGFloat(W) / m.extent.width, y: CGFloat(H) / m.extent.height))
  ctx.render(m, toBitmap: &gray, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .L8, colorSpace: nil)
  // Keep only the largest blob (the person): Vision sometimes marks a bit of desk or chair. Done on a 1/8 grid.
  let gw = W / 8, gh = H / 8
  var lab = [Int](repeating: 0, count: gw * gh), sizes = [0]
  for gy in 0..<gh { for gx in 0..<gw where gray[(gy * 8 + 4) * W + gx * 8 + 4] > 90 && lab[gy * gw + gx] == 0 {
    let id = sizes.count; var stack = [gy * gw + gx], sz = 0; lab[gy * gw + gx] = id
    while let c = stack.popLast() {
      sz += 1; let cx = c % gw, cy = c / gw
      for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
        let nx = cx + dx, ny = cy + dy
        if nx < 0 || ny < 0 || nx >= gw || ny >= gh { continue }
        let k = ny * gw + nx
        if lab[k] == 0 && gray[(ny * 8 + 4) * W + nx * 8 + 4] > 90 { lab[k] = id; stack.append(k) }
      }
    }
    sizes.append(sz)
  } }
  if sizes.count > 2, let big = sizes.indices.dropFirst().max(by: { sizes[$0] < sizes[$1] }) {
    for y in 0..<H { for x in 0..<W {                      // clear pixels whose grid cell (or its neighbours) aren't the person's
      let gx = min(gw - 1, x / 8), gy = min(gh - 1, y / 8)
      var near = false
      for dy in -1...1 { for dx in -1...1 { let nx = gx + dx, ny = gy + dy
        if nx >= 0, ny >= 0, nx < gw, ny < gh, lab[ny * gw + nx] == big { near = true } } }
      if !near { gray[y * W + x] = 0 }
    } }
  }
  var cur = gray.map { Float($0) }
  if let p = prev, smooth > 0 { for i in 0..<cur.count { cur[i] = cur[i] * (1 - smooth) + p[i] * smooth } }
  prev = cur
  fh.write(Data(cur.map { UInt8(max(0, min(255, $0))) }))
  n += 1
  if n % 30 == 0 { print(String(format: "matte %d/%d frames", n, total)) }
}
try! fh.close()
print("matte written: \(n) frames, \(a[2])")
