// fgmatte (subject lift: VNGenerateForegroundInstanceMaskRequest, 2560x1440; it keeps what the speaker touches, such as a mic)
// matte <in.mp4> <out_matte.mp4> [--fast] [--smooth 0.35] [--from S --dur D]
// A per-frame person matte of the speaker (white = speaker, black = background), for putting graphics BEHIND them: the
// clip is cut out with this matte and layered over the animation. Apple Vision person segmentation, on
// device. --smooth blends each frame's matte with the previous one (0 = none) so the edge doesn't shimmer; keep it
// under ~0.45 or fast hand moves leave a trail. Output: 1920x1080 H.264 grayscale at the source frame rate.
import AVFoundation
import CoreImage
import Vision

setvbuf(stdout, nil, _IONBF, 0)
let a = CommandLine.arguments
guard a.count >= 3 else { print("usage: matte <in.mp4> <out_matte.mp4> [--fast] [--smooth 0.35] [--from S --dur D]"); exit(1) }
func opt(_ k: String) -> String? { if let i = a.firstIndex(of: k), i + 1 < a.count { return a[i + 1] }; return nil }
let fast = a.contains("--fast")
let smooth = Float(opt("--smooth") ?? "0.35")!
let W = 2560, H = 1440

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

let url = URL(fileURLWithPath: a[2])
try? FileManager.default.removeItem(at: url)
let writer = try! AVAssetWriter(outputURL: url, fileType: .mp4)
let win = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 40_000_000]])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: win, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
writer.add(win)
reader.startReading(); writer.startWriting(); writer.startSession(atSourceTime: .zero)

let ctx = CIContext(options: [.workingColorSpace: NSNull()])
let req = VNGenerateForegroundInstanceMaskRequest()
var prev: [Float]? = nil
var gray = [UInt8](repeating: 0, count: W * H)
var n = 0, t0: CMTime? = nil
let total = Int((reader.timeRange.duration.isValid && reader.timeRange.duration.seconds < dur.seconds ? reader.timeRange.duration.seconds : dur.seconds) * Double(fps))

while let sb = out.copyNextSampleBuffer(), let px = CMSampleBufferGetImageBuffer(sb) {
  let pts = CMSampleBufferGetPresentationTimeStamp(sb)
  if t0 == nil { t0 = pts }
  let handler = VNImageRequestHandler(cvPixelBuffer: px, options: [:])
  try! handler.perform([req])
  guard let obs = req.results?.first, let mask = try? obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler) else { print("no mask at frame \(n)"); continue }
  var m = CIImage(cvPixelBuffer: mask)
  m = m.transformed(by: CGAffineTransform(scaleX: CGFloat(W) / m.extent.width, y: CGFloat(H) / m.extent.height))
  ctx.render(m, toBitmap: &gray, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .L8, colorSpace: nil)
  // Keep only the largest blob (the speaker): Vision sometimes marks a bit of desk or chair. Done on a 1/8 grid.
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
    for y in 0..<H { for x in 0..<W {                      // clear pixels whose grid cell (or its neighbours) aren't the speaker's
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
  var ob: CVPixelBuffer?
  CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &ob)
  CVPixelBufferLockBaseAddress(ob!, [])
  let base = CVPixelBufferGetBaseAddress(ob!)!.assumingMemoryBound(to: UInt8.self)
  let rb = CVPixelBufferGetBytesPerRow(ob!)
  for y in 0..<H { for x in 0..<W { let v = UInt8(max(0, min(255, cur[y * W + x]))); let o = y * rb + x * 4; base[o] = v; base[o + 1] = v; base[o + 2] = v; base[o + 3] = 255 } }
  CVPixelBufferUnlockBaseAddress(ob!, [])
  while !win.isReadyForMoreMediaData { usleep(2000) }
  adaptor.append(ob!, withPresentationTime: CMTimeSubtract(pts, t0!))
  n += 1
  if n % 30 == 0 { print(String(format: "matte %d/%d frames", n, total)) }
}
win.markAsFinished()
await writer.finishWriting()
print("matte written: \(n) frames, \(a[2])")
