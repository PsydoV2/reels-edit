import AVFoundation
import Foundation
import CoreImage
import CoreImage.CIFilterBuiltins

// render <source.mov> <edl.json> <out.mp4> <workdir> [audio | start:duration]
// Builds the edited, loudness-processed audio, assembles the jump-cut timeline
// with alternating punch-in zoom, and exports.
setvbuf(stdout, nil, _IONBF, 0)
let args = CommandLine.arguments
let srcURL = URL(fileURLWithPath: args[1])
let edl = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: args[2]))) as! [String: Any]
let outURL = URL(fileURLWithPath: args[3])
let work = args[4]
let audioOnly = args.count > 5 && args[5] == "audio"
let fourKRange = args.count > 5 && args[5].hasPrefix("4k:")
let previewRange: (Double, Double)? = { guard args.count > 5, args[5] != "audio" else { return nil }; let p = args[5].replacingOccurrences(of: "4k:", with: "").split(separator: ":").map { Double($0)! }; return (p[0], p[1]) }()

let segs = (edl["segments"] as! [[Int]]).map { ($0[0], $0[1]) }
let FR = CMTime(value: 1001, timescale: 30000)
let SR = 48000.0
let samplesPerFrame = SR * 1001.0 / 30000.0   // 1601.6

func await_<T>(_ f: @escaping () async throws -> T) -> T {
  let sem = DispatchSemaphore(value: 0); var r: T!
  Task { r = try! await f(); sem.signal() }
  sem.wait(); return r
}

let asset = AVURLAsset(url: srcURL)
let srcVideo = await_ { try await asset.loadTracks(withMediaType: .video).first! }
let srcAudio = await_ { try await asset.loadTracks(withMediaType: .audio).first! }

// ---------- 1. read the voice: the louder channel when a mic only recorded one side, else both averaged ----------
print("reading audio…")
var mic = [Float](), micR = [Float](); var eL = 0.0, eR = 0.0
do {
  let reader = try! AVAssetReader(asset: asset)
  let out = AVAssetReaderTrackOutput(track: srcAudio, outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 32, AVLinearPCMIsFloatKey: true, AVLinearPCMIsNonInterleaved: false, AVLinearPCMIsBigEndianKey: false, AVNumberOfChannelsKey: 2, AVSampleRateKey: 48000])
  reader.add(out); reader.startReading()
  while let sb = out.copyNextSampleBuffer() {
    guard let bb = CMSampleBufferGetDataBuffer(sb) else { continue }
    let len = CMBlockBufferGetDataLength(bb)
    var raw = [Float](repeating: 0, count: len / 4)
    raw.withUnsafeMutableBytes { _ = CMBlockBufferCopyDataBytes(bb, atOffset: 0, dataLength: len, destination: $0.baseAddress!) }
    var i = 0; while i + 1 < raw.count { let l = raw[i], r = raw[i + 1]; mic.append(l); micR.append(r); eL += Double(l * l); eR += Double(r * r); i += 2 }
  }
  let dB = 10 * log10((eL + 1e-9) / (eR + 1e-9))
  if dB < -12 { mic = micR } else if dB <= 12 { for i in mic.indices { mic[i] = (mic[i] + micR[i]) / 2 } }
  micR = []
  print("mic channel:", dB < -12 ? "R" : dB > 12 ? "L" : "both")
}

// ---------- 2. assemble edited audio with short fades at every cut ----------
var edited = [Float]()
var cumFrames = 0
let fadeIn = Int(0.006 * SR), fadeOut = Int(0.025 * SR)
for (s, e) in segs {
  let n = e - s
  let a0 = Int((Double(cumFrames) * samplesPerFrame).rounded())
  let a1 = Int((Double(cumFrames + n) * samplesPerFrame).rounded())
  let len = a1 - a0
  let src0 = Int((Double(s) * samplesPerFrame).rounded())
  var chunk = [Float](repeating: 0, count: len)
  for k in 0..<len { let idx = src0 + k; chunk[k] = idx < mic.count ? mic[idx] : 0 }
  for k in 0..<min(fadeIn, len) { chunk[k] *= Float(k) / Float(fadeIn) }
  for k in 0..<min(fadeOut, len) { chunk[len - 1 - k] *= Float(k) / Float(fadeOut) }
  edited.append(contentsOf: chunk)
  cumFrames += n
}
mic = []
print(String(format: "edited audio: %.1fs", Double(edited.count) / SR))

// ---------- 3. DSP ----------
struct Biquad {
  var b0, b1, b2, a1, a2: Double; var z1 = 0.0, z2 = 0.0
  mutating func run(_ x: Double) -> Double { let y = b0*x + z1; z1 = b1*x - a1*y + z2; z2 = b2*x - a2*y; return y }
}
func highpass(_ f: Double) -> Biquad {
  let w = 2 * Double.pi * f / SR, q = 0.7071, al = sin(w) / (2*q), c = cos(w), a0 = 1 + al
  return Biquad(b0: (1+c)/2/a0, b1: -(1+c)/a0, b2: (1+c)/2/a0, a1: -2*c/a0, a2: (1-al)/a0)
}
// BS.1770 integrated loudness, reported for a dual-mono stereo file
func lufs(_ x: [Float]) -> Double {
  var s1 = Biquad(b0: 1.53512485958697, b1: -2.69169618940638, b2: 1.19839281085285, a1: -1.69065929318241, a2: 0.73248077421585)
  var s2 = Biquad(b0: 1, b1: -2, b2: 1, a1: -1.99004745483398, a2: 0.99007225036621)
  let step = Int(0.1 * SR)
  var sq = [Double](); sq.reserveCapacity(x.count / step + 1)
  var acc = 0.0, n = 0
  for v in x { let k = s2.run(s1.run(Double(v))); acc += k*k; n += 1; if n == step { sq.append(acc / Double(n)); acc = 0; n = 0 } }
  var blocks = [Double]()
  if sq.count >= 4 { for i in 0...(sq.count - 4) { blocks.append((sq[i] + sq[i+1] + sq[i+2] + sq[i+3]) / 4 * 2) } }
  func L(_ z: Double) -> Double { -0.691 + 10 * log10(z) }
  let abs = blocks.filter { L($0) > -70 }
  let rel = L(abs.reduce(0, +) / Double(abs.count)) - 10
  let gated = abs.filter { L($0) > rel }
  return L(gated.reduce(0, +) / Double(gated.count))
}

var hp = highpass(80)
var x = edited.map { Float(hp.run(Double($0))) }
edited = []
let L0 = lufs(x)
print(String(format: "loudness before: %.1f LUFS", L0))

// pre-gain to -20 LUFS, then compress
var g0 = Float(pow(10, (-20 - L0) / 20))
for i in x.indices { x[i] *= g0 }
do {
  let thr = -26.0, ratio = 3.0, knee = 6.0
  let det = exp(-1 / (0.010 * SR)), att = exp(-1 / (0.005 * SR)), rel = exp(-1 / (0.120 * SR))
  var ms = 0.0, gr = 0.0
  for i in x.indices {
    let v = Double(x[i]); ms = det * ms + (1 - det) * v * v
    let lvl = 10 * log10(ms + 1e-12)
    var target = 0.0
    let over = lvl - thr
    if over > knee / 2 { target = -(over - over / ratio) }
    else if over > -knee / 2 { let k = over + knee / 2; target = -((1 - 1 / ratio) * k * k / (2 * knee)) }
    gr = target < gr ? att * gr + (1 - att) * target : rel * gr + (1 - rel) * target
    x[i] = Float(v * pow(10, gr / 20))
  }
}
let L1 = lufs(x)
let makeup = Float(pow(10, (-14 - L1) / 20))
for i in x.indices { x[i] *= makeup }

// ---------- SFX bus: library samples (synth only as a stand-in), mixed under the voice ----------
struct XorShift { var s: UInt64; mutating func next() -> Float { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return Float(s % 2_000_001) / 1_000_000 - 1 } }
func synth(_ kind: String) -> [Float] {
  var rng = XorShift(s: 0x9E3779B97F4A7C15 &+ UInt64(kind.count))
  let sr = Float(SR)
  func bandNoise(_ dur: Float, _ fc: (Float) -> Float, _ env: (Float) -> Float, q: Float = 0.6) -> [Float] {
    let n = Int(dur * sr); var o = [Float](repeating: 0, count: n); var low: Float = 0, band: Float = 0
    for i in 0..<n { let u = Float(i) / Float(n); let f = 2 * sinf(.pi * min(fc(u), 9000) / sr)
      let xin = rng.next(); low += f * band; let high = xin - low - q * band; band += f * high; o[i] = band * env(u) }
    return o
  }
  var o: [Float]
  switch kind {
  case "whoosh": o = bandNoise(0.46, { 350 + 3400 * powf(sinf(.pi * $0), 1.4) }, { powf(sinf(.pi * min(1, $0 * 1.15)), 2.4) })
  case "swish":  o = bandNoise(0.22, { 1400 + 5200 * sinf(.pi * $0) }, { powf(sinf(.pi * $0), 2.0) }, q: 0.9)
  case "riser":  o = bandNoise(0.95, { 300 + 4200 * $0 * $0 }, { powf($0, 2.2) * (1 - max(0, ($0 - 0.93) * 14)) })
  case "pop":
    let n = Int(0.12 * sr); o = [Float](repeating: 0, count: n); var ph: Float = 0
    for i in 0..<n { let t = Float(i) / sr; let f = 280 + 900 * expf(-t / 0.018); ph += 2 * .pi * f / sr
      o[i] = sinf(ph) * expf(-t / 0.028) + (i < 90 ? rng.next() * 0.35 * (1 - Float(i) / 90) : 0) }
  case "tick":
    let n = Int(0.03 * sr); o = (0..<n).map { i in let t = Float(i) / sr; return sinf(2 * .pi * 2700 * t) * expf(-t / 0.005) }
  case "ding":
    let n = Int(0.55 * sr); o = (0..<n).map { i in let t = Float(i) / sr
      return (sinf(2 * .pi * 1320 * t) + 0.45 * sinf(2 * .pi * 1980 * t) + 0.2 * sinf(2 * .pi * 2640 * t)) * expf(-t / 0.16) * min(1, t / 0.002) }
  case "impact":
    let n = Int(0.75 * sr); o = [Float](repeating: 0, count: n); var ph: Float = 0; var lp: Float = 0
    for i in 0..<n { let t = Float(i) / sr; let f = 48 + 40 * expf(-t / 0.05); ph += 2 * .pi * f / sr
      lp += 0.08 * (rng.next() - lp)
      o[i] = sinf(ph) * expf(-t / 0.2) + lp * 2.5 * expf(-t / 0.04) }
  default: o = []
  }
  let pk = o.map { abs($0) }.max() ?? 1
  return o.map { $0 / max(pk, 1e-6) }
}
// Sounds come from the effects library ($SFX_LIB, default the kit in the reels-shared skill):
// <lib>/<kind>.wav, or <kind>-1.wav, <kind>-2.wav ... taken in turn so repeats vary. An event may name its own "file"
// (absolute path). <lib>/levels.json holds optional per-kind trims in dB. The synth above only stands in for a kind
// the library doesn't have yet, and the run says which.
let sfxLib = ProcessInfo.processInfo.environment["SFX_LIB"] ?? ((ProcessInfo.processInfo.environment["HOME"] ?? NSHomeDirectory()) + "/.claude/skills/reels-shared/kit/sfx")
let sfxTrim = ((try? JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: "\(sfxLib)/levels.json")))) as? [String: NSNumber]) ?? [:]
let libNames = ((try? FileManager.default.contentsOfDirectory(atPath: sfxLib)) ?? []).filter { $0.lowercased().hasSuffix(".wav") && !$0.hasPrefix("._") }.sorted()
func libraryFiles(_ kind: String) -> [String] { libNames.filter { $0 == "\(kind).wav" || $0.hasPrefix("\(kind)-") } }
func loadSample(_ path: String) -> [Float]? {
  guard let f = try? AVAudioFile(forReading: URL(fileURLWithPath: path)), f.length > 0,
        let mono = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: SR, channels: 1, interleaved: false),
        let conv = AVAudioConverter(from: f.processingFormat, to: mono),
        let src = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: AVAudioFrameCount(f.length)) else { return nil }
  conv.downmix = true
  do { try f.read(into: src) } catch { return nil }
  let cap = AVAudioFrameCount(Double(f.length) * SR / f.processingFormat.sampleRate) + 4096
  guard let dst = AVAudioPCMBuffer(pcmFormat: mono, frameCapacity: cap) else { return nil }
  var fed = false
  _ = conv.convert(to: dst, error: nil) { _, status in
    if fed { status.pointee = .endOfStream; return nil }
    fed = true; status.pointee = .haveData; return src
  }
  let o = Array(UnsafeBufferPointer(start: dst.floatChannelData![0], count: Int(dst.frameLength)))
  let pk = o.map { abs($0) }.max() ?? 0
  return pk > 1e-6 ? o.map { $0 / pk } : nil   // peak-normalised like the synth, so the gains keep their meaning
}
let sfxEvents = ((try? JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: "\(work)/plan.json")))) as? [String: Any])?["sfx"] as? [[String: Any]] ?? []
var sfxCache: [String: [Float]] = [:], sfxTurn: [String: Int] = [:], fromLib = 0, standIns = Set<String>()
for ev in sfxEvents {
  let kind = ev["kind"] as? String ?? "", t = (ev["t"] as! NSNumber).doubleValue, db = (ev["gain"] as? NSNumber)?.doubleValue ?? -26
  var path = ev["file"] as? String
  if path == nil { let files = libraryFiles(kind); if !files.isEmpty { let k = sfxTurn[kind, default: 0]; sfxTurn[kind] = k + 1; path = "\(sfxLib)/\(files[k % files.count])" } }
  let key = path ?? "synth:\(kind)"
  if sfxCache[key] == nil { sfxCache[key] = path.flatMap(loadSample) ?? synth(kind) }
  if path == nil { standIns.insert(kind) } else { fromLib += 1 }
  let buf = sfxCache[key]!, g = Float(pow(10, (db + (sfxTrim[kind]?.doubleValue ?? 0)) / 20)), at = Int(t * SR)
  for k in 0..<buf.count where at + k >= 0 && at + k < x.count { x[at + k] += buf[k] * g }
}
print("sfx mixed: \(sfxEvents.count) events, \(fromLib) from the library" + (standIns.isEmpty ? "" : "; synth stand-ins for \(standIns.sorted().joined(separator: ", ")): add them to \(sfxLib)"))

// lookahead peak limiter, ceiling -1.5 dBFS
do {
  let ceil = Float(pow(10, -1.5 / 20)), look = Int(0.005 * SR), relC = Float(1 - exp(-1 / (0.060 * SR)))
  let n = x.count
  var g = [Float](repeating: 1, count: n)
  for i in 0..<n { let a = abs(x[i]); if a > ceil { g[i] = ceil / a } }
  // sliding min over [i, i+look]
  var h = [Float](repeating: 1, count: n)
  var dq = [Int](); var head = 0
  var j = 0
  for i in 0..<n {
    while j < n && j <= i + look { while dq.count > head && g[dq.last!] >= g[j] { dq.removeLast() }; dq.append(j); j += 1 }
    while dq[head] < i { head += 1 }
    h[i] = g[dq[head]]
    if head > 4096 { dq.removeFirst(head); head = 0 }
  }
  var r: Float = 1
  for i in 0..<n { r = min(h[i], r + (1 - r) * relC); h[i] = r }
  var sum: Float = 0
  for i in 0..<n {
    sum += h[i]; if i >= look { sum -= h[i - look] }
    let avg = sum / Float(min(i + 1, look))
    x[i] = max(-ceil, min(ceil, x[i] * avg))
  }
}
// fade the last 0.8s to silence
do { let n = Int(0.8 * SR); for k in 0..<n { x[x.count - 1 - k] *= Float(k) / Float(n) } }
let L2 = lufs(x)
print(String(format: "loudness after: %.1f LUFS, peak %.1f dBFS", L2, 20 * log10(Double(x.map { abs($0) }.max()!))))

// write stereo (dual-mono) 24-bit WAV
let audioURL = URL(fileURLWithPath: "\(work)/edit_audio.wav")
try? FileManager.default.removeItem(at: audioURL)
do {
  let fmt = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: SR, channels: 2, interleaved: false)!
  let f = try! AVAudioFile(forWriting: audioURL, settings: [AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: SR, AVNumberOfChannelsKey: 2, AVLinearPCMBitDepthKey: 24, AVLinearPCMIsFloatKey: false], commonFormat: .pcmFormatFloat32, interleaved: false)
  let chunk = 1 << 16
  var p = 0
  while p < x.count {
    let n = min(chunk, x.count - p)
    let b = AVAudioPCMBuffer(pcmFormat: fmt, frameCapacity: AVAudioFrameCount(n))!
    b.frameLength = AVAudioFrameCount(n)
    for k in 0..<n { b.floatChannelData![0][k] = x[p + k]; b.floatChannelData![1][k] = x[p + k] }
    try! f.write(from: b); p += n
  }
  f.close()
}
x = []
if audioOnly { print("audio written"); exit(0) }


// ---------- 4. timeline + custom compositor (v3: layouts, morphs, whips, overlays) ----------
let W = 3840.0, H = 2160.0
let frameRect = CGRect(x: 0, y: 0, width: W, height: H)

enum Layout: String { case full = "FULL", split = "SPLIT", hero = "HERO", take = "TAKE" }
struct ZoomEv { let t: Double; let s: Double; let dur: Double; var x = 0.0 }   // x: sideways reframe, fraction of the width
struct Sec {
  let name: String; let start: Double; let end: Double; let layout: Layout
  let kind: String            // "opaque" | "overlay" | "none"
  var trackA: CMPersistentTrackID = kCMPersistentTrackID_Invalid   // opaque, or overlay-on-black
  var trackB: CMPersistentTrackID = kCMPersistentTrackID_Invalid   // overlay-on-white
}

// cubic-bezier easing
func bezier(_ x1: Double, _ y1: Double, _ x2: Double, _ y2: Double) -> (Double) -> Double {
  return { x in
    if x <= 0 { return 0 }; if x >= 1 { return 1 }
    var u = x
    for _ in 0..<12 {
      let bx = 3 * (1 - u) * (1 - u) * u * x1 + 3 * (1 - u) * u * u * x2 + u * u * u - x
      let dx = 3 * (1 - u) * (1 - u) * x1 + 6 * (1 - u) * u * (x2 - x1) + 3 * u * u * (1 - x2)
      if abs(dx) < 1e-6 { break }
      u = max(0, min(1, u - bx / dx))
    }
    return 3 * (1 - u) * (1 - u) * u * y1 + 3 * (1 - u) * u * u * y2 + u * u * u
  }
}
let zoomEase = bezier(0.72, 0.0, 0.22, 1.10)
let morphEase = bezier(0.70, 0.0, 0.20, 1.10)
let whipEase = bezier(0.80, 0.0, 0.20, 1.0)

final class Config: @unchecked Sendable {
  nonisolated(unsafe) static var zooms: [ZoomEv] = []
  nonisolated(unsafe) static var secs: [Sec] = []
  nonisolated(unsafe) static var headTrack: CMPersistentTrackID = kCMPersistentTrackID_Invalid
  nonisolated(unsafe) static var total = 0.0
  nonisolated(unsafe) static var pip = CGRect.zero, card = CGRect.zero     // CI coords (origin bottom-left)
  nonisolated(unsafe) static var faceX = 0.51 * W
  static let face = CGPoint(x: 0.51 * W, y: 0.60 * H)
  static let morphDur = 0.48, whipDur = 0.24, takeDur = 0.34
}

func zoomAt(_ t: Double) -> (s: Double, x: Double) {
  var val = 1.0, xo = 0.0
  for ev in Config.zooms {
    if ev.t > t { break }
    if ev.dur == 0 { val = ev.s; xo = ev.x } else {
      let u = (t - ev.t) / ev.dur, k = u >= 1 ? 1.0 : zoomEase(u)
      val += (ev.s - val) * k; xo += (ev.x - xo) * k
    }
  }
  return (val, xo)
}

// where the head sits for a layout, and which part of the source frame it shows
func headRect(_ l: Layout) -> CGRect { l == .full ? frameRect : (l == .split ? Config.card : Config.pip) }
func headCrop(_ l: Layout) -> CGRect {
  switch l {
  case .split:   // face-anchored portrait crop that matches the card aspect
    let cw = H * Config.card.width / Config.card.height
    return CGRect(x: min(max(Config.faceX - cw / 2, 0), W - cw), y: 0, width: cw, height: H)
  default: return frameRect
  }
}
func lerp(_ a: CGRect, _ b: CGRect, _ p: Double) -> CGRect {
  CGRect(x: a.minX + (b.minX - a.minX) * p, y: a.minY + (b.minY - a.minY) * p,
         width: a.width + (b.width - a.width) * p, height: a.height + (b.height - a.height) * p)
}

final class Instr: NSObject, AVVideoCompositionInstructionProtocol {
  let timeRange: CMTimeRange
  let enablePostProcessing = false
  let containsTweening = true
  let requiredSourceTrackIDs: [NSValue]?
  let passthroughTrackID = kCMPersistentTrackID_Invalid
  init(_ r: CMTimeRange, _ ids: [CMPersistentTrackID]) { timeRange = r; requiredSourceTrackIDs = ids.map { NSNumber(value: $0) } }
}

final class Compositor: NSObject, AVVideoCompositing {
  let sourcePixelBufferAttributes: [String: any Sendable]? = [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA]
  let requiredPixelBufferAttributesForRenderContext: [String: any Sendable] = [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA]
  let ctx = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull(), .cacheIntermediates: false])
  func renderContextChanged(_ newRenderContext: AVVideoCompositionRenderContext) {}

  func rr(_ r: CGRect, _ radius: Double, _ c: CIColor) -> CIImage {
    let g = CIFilter.roundedRectangleGenerator(); g.extent = r; g.radius = Float(radius); g.color = c
    return g.outputImage!.cropped(to: r)
  }
  func frame(_ req: AVAsynchronousVideoCompositionRequest, _ id: CMPersistentTrackID) -> CIImage? {
    guard id != kCMPersistentTrackID_Invalid, let b = req.sourceFrame(byTrackID: id) else { return nil }
    return CIImage(cvPixelBuffer: b).cropped(to: frameRect)
  }
  // overlay rendered twice (on black, on white): over(bg) = B + bg * (Wt - B)
  func overlay(_ req: AVAsynchronousVideoCompositionRequest, _ s: Sec, over bg: CIImage, opacity: Double) -> CIImage {
    guard let b = frame(req, s.trackA), let w = frame(req, s.trackB) else { return bg }
    let keep = w.applyingFilter("CIDifferenceBlendMode", parameters: [kCIInputBackgroundImageKey: b])
    let comp = bg.applyingFilter("CIMultiplyCompositing", parameters: [kCIInputBackgroundImageKey: keep])
      .applyingFilter("CIAdditionCompositing", parameters: [kCIInputBackgroundImageKey: b]).cropped(to: frameRect)
    if opacity >= 0.999 { return comp }
    return CIFilter(name: "CIDissolveTransition", parameters: [kCIInputImageKey: bg, kCIInputTargetImageKey: comp, kCIInputTimeKey: opacity])!.outputImage!.cropped(to: frameRect)
  }
  func dissolve(_ a: CIImage, _ b: CIImage, _ p: Double) -> CIImage {
    CIFilter(name: "CIDissolveTransition", parameters: [kCIInputImageKey: a, kCIInputTargetImageKey: b, kCIInputTimeKey: max(0, min(1, p))])!.outputImage!.cropped(to: frameRect)
  }
  func whip(_ a: CIImage, _ b: CIImage, _ u: Double, vertical: Bool = false) -> CIImage {
    let p = whipEase(u), blur = sin(.pi * min(1, u)) * 90
    let (dx, dy) = vertical ? (0.0, H) : (W, 0.0)
    // vertical whip: the outgoing frame exits upward, the incoming rises from below (same direction, velocity matched)
    let ao = a.transformed(by: CGAffineTransform(translationX: -dx * p, y: dy * p))
    let bo = b.transformed(by: CGAffineTransform(translationX: dx * (1 - p), y: -dy * (1 - p)))
    let both = bo.composited(over: ao).cropped(to: frameRect)
    if blur < 1 { return both }
    return both.clampedToExtent().applyingFilter("CIMotionBlur", parameters: [kCIInputRadiusKey: blur, kCIInputAngleKey: vertical ? Double.pi / 2 : 0]).cropped(to: frameRect)
  }
  // steady-state picture for one section in its own layout (used on both sides of a takeover whip)
  func still(_ req: AVAsynchronousVideoCompositionRequest, _ s: Sec, _ head: CIImage) -> CIImage {
    let dark = CIImage(color: CIColor(red: 0.03, green: 0.03, blue: 0.04)).cropped(to: frameRect)
    switch s.layout {
    case .take: return (s.kind == "opaque" ? frame(req, s.trackA) : nil) ?? dark
    case .full: return s.kind == "overlay" ? overlay(req, s, over: head, opacity: 1) : head
    default:
      let under = (s.kind == "opaque" ? frame(req, s.trackA) : nil) ?? dark
      return headInRect(head, crop: headCrop(s.layout), rect: headRect(s.layout), ring: 8, radius: 56, under: under)
    }
  }
  func headInRect(_ head: CIImage, crop: CGRect, rect r: CGRect, ring: Double, radius: Double, under: CIImage) -> CIImage {
    let k = r.height / crop.height
    let placed = head.cropped(to: crop)
      .transformed(by: CGAffineTransform(translationX: -crop.minX, y: -crop.minY).concatenating(CGAffineTransform(scaleX: k, y: k)).concatenating(CGAffineTransform(translationX: r.minX + (r.width - crop.width * k) / 2, y: r.minY)))
    let masked = placed.applyingFilter("CISourceInCompositing", parameters: [kCIInputBackgroundImageKey: rr(r, radius, .white)])
    let ringImg = rr(r.insetBy(dx: -ring, dy: -ring), radius + ring, CIColor(red: 1.0, green: 0.42, blue: 0.0, alpha: min(1, ring / 8)))
    let shadow = rr(r.offsetBy(dx: 0, dy: -24), radius, CIColor(red: 0, green: 0, blue: 0, alpha: 0.6 * min(1, ring / 8)))
      .applyingGaussianBlur(sigma: 34).cropped(to: frameRect)
    return masked.composited(over: ringImg).composited(over: shadow).composited(over: under)
  }

  func startRequest(_ req: AVAsynchronousVideoCompositionRequest) {
    autoreleasepool {
      let t = req.compositionTime.seconds
      guard let hb = req.sourceFrame(byTrackID: Config.headTrack), let out = req.renderContext.newPixelBuffer() else {
        req.finish(with: NSError(domain: "render", code: 1)); return
      }
      let secs = Config.secs
      let si = secs.lastIndex { $0.start <= t + 1e-6 } ?? 0
      let s = secs[si]
      let prev: Sec? = si > 0 ? secs[si - 1] : nil
      let since = t - s.start
      let takeSwitch = prev != nil && (prev!.layout == .take || s.layout == .take) && since < Config.takeDur
      let morphing = !takeSwitch && prev != nil && prev!.layout != s.layout && since < Config.morphDur
      let whipping = !takeSwitch && prev != nil && prev!.layout == s.layout && s.layout != .full && since < Config.whipDur
      let m = morphing ? morphEase(since / Config.morphDur) : 1.0

      // head source, with the punch-in/zoom only applied while full-frame
      var (zs, zx) = zoomAt(t)
      if s.layout != .full && !(takeSwitch && prev!.layout == .full) { let keep = morphing && prev!.layout == .full ? max(0, 1 - m) : 0; zs = 1.0 + (zs - 1.0) * keep; zx *= keep }
      let f = Config.face
      // a sideways reframe can only use the margin the zoom gives, so the frame edge never shows
      let shift = min(max(zx * W, -(zs - 1) * (W - f.x)), (zs - 1) * f.x)
      let head = CIImage(cvPixelBuffer: hb)
        .transformed(by: CGAffineTransform(a: zs, b: 0, c: 0, d: zs, tx: (1 - zs) * f.x + shift, ty: (1 - zs) * f.y)).cropped(to: frameRect)

      // backgrounds of the outgoing / incoming sections (opaque graphics only)
      let bgNow = s.kind == "opaque" ? frame(req, s.trackA) : nil
      let bgPrev = (prev?.kind == "opaque" && (morphing || whipping)) ? frame(req, prev!.trackA) : nil
      var img: CIImage
      let fromL = morphing ? prev!.layout : s.layout
      let rect = morphing ? lerp(headRect(fromL), headRect(s.layout), m) : headRect(s.layout)
      let crop = morphing ? lerp(headCrop(fromL), headCrop(s.layout), max(0, min(1, m))) : headCrop(s.layout)
      let ringFull = 8.0, radFull = 56.0
      let w0 = fromL == .full ? 0.0 : 1.0, w1 = s.layout == .full ? 0.0 : 1.0
      let boxness = max(0, min(1, w0 + (w1 - w0) * (morphing ? m : 1)))

      if takeSwitch {
        // takeovers enter and leave on a vertical motion-blurred whip of the whole picture
        img = whip(still(req, prev!, head), still(req, s, head), since / Config.takeDur, vertical: true)
      } else if s.layout == .take {
        img = still(req, s, head)
      } else if s.layout == .full && !morphing {
        img = head
      } else {
        var under: CIImage = bgNow ?? bgPrev ?? CIImage(color: CIColor(red: 0.03, green: 0.03, blue: 0.04)).cropped(to: frameRect)
        if whipping, let a = bgPrev, let b = bgNow { under = whip(a, b, since / Config.whipDur) }
        else if morphing, let a = bgPrev, let b = bgNow { under = dissolve(a, b, m) }
        img = boxness < 0.001 && rect.width >= W - 1 ? head
          : headInRect(head, crop: crop, rect: rect, ring: ringFull * boxness, radius: radFull * boxness, under: under)
      }
      // overlays: incoming fades in after the morph, outgoing fades out during it
      if !takeSwitch, let p = prev, p.kind == "overlay", morphing || (since < 0.3 && p.layout == .full && s.layout == .full) {
        img = overlay(req, p, over: img, opacity: morphing ? max(0, 1 - m * 2.2) : max(0, 1 - since / 0.3))
      }
      if !takeSwitch && s.kind == "overlay" { img = overlay(req, s, over: img, opacity: morphing ? max(0, min(1, (m - 0.5) * 2)) : 1) }

      let fadeLeft = Config.total - t
      if fadeLeft < 0.8 {
        let a = CGFloat(max(0, fadeLeft / 0.8))
        img = img.applyingFilter("CIColorMatrix", parameters: ["inputRVector": CIVector(x: a, y: 0, z: 0, w: 0),
          "inputGVector": CIVector(x: 0, y: a, z: 0, w: 0), "inputBVector": CIVector(x: 0, y: 0, z: a, w: 0)])
      }
      ctx.render(img.cropped(to: frameRect), to: out, bounds: frameRect, colorSpace: nil)
      req.finish(withComposedVideoFrame: out)
    }
  }
}

print("building timeline…")
let plan = (try? JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: "\(work)/plan.json")))) as? [String: Any] ?? [:]
Config.zooms = ((plan["zooms"] as? [[String: Any]]) ?? []).map { ZoomEv(t: ($0["t"] as! NSNumber).doubleValue, s: ($0["s"] as! NSNumber).doubleValue, dur: ($0["dur"] as! NSNumber).doubleValue, x: ($0["x"] as? NSNumber)?.doubleValue ?? 0) }
func ciRect(_ d: [String: Double]) -> CGRect { CGRect(x: d["x"]!, y: H - d["y"]! - d["h"]!, width: d["w"]!, height: d["h"]!) }
Config.pip = ciRect((plan["pip"] as? [String: Double]) ?? ["x": 80, "y": 80, "w": 1120, "h": 630])
Config.card = ciRect((plan["card"] as? [String: Double]) ?? ["x": 2400, "y": 92, "w": 1360, "h": 1900])

let comp = AVMutableComposition()
let vt = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
let at = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
var cursor = CMTime.zero
for (s, e) in segs {
  let r = CMTimeRange(start: CMTimeMultiply(FR, multiplier: Int32(s)), duration: CMTimeMultiply(FR, multiplier: Int32(e - s)))
  try! vt.insertTimeRange(r, of: srcVideo, at: cursor)
  cursor = CMTimeAdd(cursor, r.duration)
}
let total = cursor
Config.headTrack = vt.trackID
Config.total = total.seconds
let editedAudio = AVURLAsset(url: audioURL)
let eat = await_ { try await editedAudio.loadTracks(withMediaType: .audio).first! }
let audioDur = await_ { try await editedAudio.load(.duration) }
try! at.insertTimeRange(CMTimeRange(start: .zero, duration: CMTimeMinimum(audioDur, total)), of: eat, at: .zero)

// graphics: two alternating lanes so the outgoing section is still decodable during a transition
let laneA = [comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!,
             comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!]
let laneB = [comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!,
             comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!]
func place(_ url: URL, on track: AVMutableCompositionTrack, at st: Double, maxDur: Double) -> Bool {
  guard FileManager.default.fileExists(atPath: url.path) else { return false }
  let a = AVURLAsset(url: url)
  guard let tr = await_({ try await a.loadTracks(withMediaType: .video).first }) else { return false }
  let d = CMTimeMinimum(await_ { try await a.load(.duration) }, CMTime(seconds: maxDur, preferredTimescale: 30000))
  try! track.insertTimeRange(CMTimeRange(start: .zero, duration: d), of: tr, at: CMTime(seconds: st, preferredTimescale: 30000))
  return true
}
var secs: [Sec] = []
for (i, g) in ((plan["sections"] as? [[String: Any]]) ?? []).enumerated() {
  let name = g["name"] as! String
  let st = (g["start"] as! NSNumber).doubleValue, en = (g["end"] as! NSNumber).doubleValue
  var sec = Sec(name: name, start: st, end: en, layout: Layout(rawValue: g["layout"] as! String)!, kind: g["kind"] as? String ?? "none")
  let lanes = i % 2 == 0 ? laneA : laneB
  let tailDur = min(en - st + Config.morphDur + 0.1, total.seconds - st)   // nothing may run past the edit, or the export refuses
  if sec.kind == "opaque" {
    if place(URL(fileURLWithPath: "\(work)/gfx/\(name).mp4"), on: lanes[0], at: st, maxDur: tailDur) { sec.trackA = lanes[0].trackID }
    else { print("  (missing render for \(name))"); sec = Sec(name: name, start: st, end: en, layout: sec.layout, kind: "none") }
  } else if sec.kind == "overlay" {
    let okB = place(URL(fileURLWithPath: "\(work)/gfx/\(name)_k.mp4"), on: lanes[0], at: st, maxDur: tailDur)
    let okW = place(URL(fileURLWithPath: "\(work)/gfx/\(name)_w.mp4"), on: lanes[1], at: st, maxDur: tailDur)
    if okB && okW { sec.trackA = lanes[0].trackID; sec.trackB = lanes[1].trackID }
    else { print("  (missing render for \(name))"); sec = Sec(name: name, start: st, end: en, layout: sec.layout, kind: "none") }
  }
  secs.append(sec)
}
if secs.isEmpty { secs = [Sec(name: "all", start: 0, end: total.seconds, layout: .full, kind: "none")] }
Config.secs = secs
print("sections: \(secs.count)  layouts: \(Dictionary(grouping: secs, by: { $0.layout.rawValue }).mapValues { $0.count })")

// one instruction per section; it may also need the previous section's lanes during the transition
var instrs: [Instr] = []
for (i, s) in secs.enumerated() {
  let st = CMTime(seconds: s.start, preferredTimescale: 30000)
  let en = i + 1 < secs.count ? CMTime(seconds: secs[i + 1].start, preferredTimescale: 30000) : total
  guard en > st else { continue }
  var ids = [Config.headTrack]
  for t in [s.trackA, s.trackB] where t != kCMPersistentTrackID_Invalid { ids.append(t) }
  if i > 0 { for t in [secs[i - 1].trackA, secs[i - 1].trackB] where t != kCMPersistentTrackID_Invalid && !ids.contains(t) { ids.append(t) } }
  instrs.append(Instr(CMTimeRange(start: st, end: en), ids))
}
if let first = instrs.first, first.timeRange.start > .zero {
  instrs.insert(Instr(CMTimeRange(start: .zero, end: first.timeRange.start), [Config.headTrack]), at: 0)
}
let vc = AVMutableVideoComposition()
vc.customVideoCompositorClass = Compositor.self
vc.renderSize = CGSize(width: W, height: H)
vc.frameDuration = FR
vc.instructions = instrs
print(String(format: "timeline: %d cuts, %d zoom events, %.1fs", segs.count, Config.zooms.count, total.seconds))
final class VDel: NSObject, AVVideoCompositionValidationHandling {
  func videoComposition(_ vc: AVVideoComposition, shouldContinueValidatingAfterFindingInvalidValueForKey key: String) -> Bool { print("  invalid:", key); return true }
  func videoComposition(_ vc: AVVideoComposition, shouldContinueValidatingAfterFindingEmptyTimeRange r: CMTimeRange) -> Bool { print("  gap:", r.start.seconds, r.duration.seconds); return true }
  func videoComposition(_ vc: AVVideoComposition, shouldContinueValidatingAfterFindingInvalidTimeRangeIn i: any AVVideoCompositionInstructionProtocol) -> Bool { print("  bad range:", i.timeRange.start.seconds, i.timeRange.duration.seconds); return true }
  func videoComposition(_ vc: AVVideoComposition, shouldContinueValidatingAfterFindingInvalidTrackIDIn i: any AVVideoCompositionInstructionProtocol, layerInstruction: AVVideoCompositionLayerInstruction, asset: AVAsset) -> Bool { print("  bad track"); return true }
}
print("comp duration \(String(format: "%.3f", comp.duration.seconds))  instructions end \(String(format: "%.3f", instrs.last!.timeRange.end.seconds))  valid:", vc.isValid(for: comp, timeRange: CMTimeRange(start: .zero, duration: comp.duration), validationDelegate: VDel()))

// ---------- 5. export ----------
try? FileManager.default.removeItem(at: outURL)
let preset = (previewRange == nil || fourKRange) ? AVAssetExportPresetHEVCHighestQuality : AVAssetExportPreset1920x1080
let ex = AVAssetExportSession(asset: comp, presetName: preset)!
ex.videoComposition = vc
ex.outputURL = outURL
ex.outputFileType = .mp4
ex.shouldOptimizeForNetworkUse = true
if let (ps, pd) = previewRange { ex.timeRange = CMTimeRange(start: CMTime(seconds: ps, preferredTimescale: 600), duration: CMTime(seconds: pd, preferredTimescale: 600)) }
let done = DispatchSemaphore(value: 0)
let t0 = Date()
ex.exportAsynchronously { done.signal() }
while done.wait(timeout: .now() + 15) == .timedOut {
  let p = Double(ex.progress)
  let el = Date().timeIntervalSince(t0)
  print(String(format: "export %.1f%%  elapsed %.0fs  eta %.0fs", p * 100, el, p > 0.01 ? el / p - el : 0))
}
print("export status:", ex.status.rawValue, ex.error.map { "\($0)" } ?? "ok", String(format: "in %.0fs", Date().timeIntervalSince(t0)))
