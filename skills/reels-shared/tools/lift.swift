// lift W H [px py]: a crisp subject matte per frame with Vision's foreground-instance mask (Photos' "lift subject").
// Reads raw RGB24 frames of W x H from stdin, writes one raw 8-bit gray matte of W x H per frame to stdout.
// (px, py), 0-1 from the top left, picks the instance under that point (the face); without it every instance is kept.
// Much sharper than VNGeneratePersonSegmentationRequest on a cap or hair edge, about
// 0.45 s a frame on a 1160x720 crop, so cutout.py runs several of these side by side.
import Foundation
import Vision
import CoreImage
import CoreVideo

let a = CommandLine.arguments
guard a.count >= 3, let W = Int(a[1]), let H = Int(a[2]) else { FileHandle.standardError.write("usage: lift W H [px py]\n".data(using: .utf8)!); exit(1) }
let pick: (Double, Double)? = a.count >= 5 ? (Double(a[3])!, Double(a[4])!) : nil
let inSize = W * H * 3
let stdin = FileHandle.standardInput, stdout = FileHandle.standardOutput
let cs = CGColorSpaceCreateDeviceRGB()
var n = 0
func readFrame() -> Data? {
  var d = Data(); d.reserveCapacity(inSize)
  while d.count < inSize { let c = stdin.readData(ofLength: inSize - d.count); if c.isEmpty { return nil }; d.append(c) }
  return d
}
while let frame = readFrame() {
  var out = [UInt8](repeating: 0, count: W * H)
  // RGB24 -> RGBA for CGImage
  var rgba = [UInt8](repeating: 255, count: W * H * 4)
  frame.withUnsafeBytes { (p: UnsafeRawBufferPointer) in
    let s = p.bindMemory(to: UInt8.self)
    for i in 0..<(W * H) { rgba[i * 4] = s[i * 3]; rgba[i * 4 + 1] = s[i * 3 + 1]; rgba[i * 4 + 2] = s[i * 3 + 2] }
  }
  let prov = CGDataProvider(data: Data(rgba) as CFData)!
  let img = CGImage(width: W, height: H, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: W * 4, space: cs,
                    bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue), provider: prov, decode: nil,
                    shouldInterpolate: false, intent: .defaultIntent)!
  let req = VNGenerateForegroundInstanceMaskRequest()
  let h = VNImageRequestHandler(cgImage: img)
  if (try? h.perform([req])) != nil, let obs = req.results?.first {
    var inst = obs.allInstances
    if let (px, py) = pick {
      let lab = obs.instanceMask
      CVPixelBufferLockBaseAddress(lab, .readOnly)
      let lw = CVPixelBufferGetWidth(lab), lh = CVPixelBufferGetHeight(lab), bpr = CVPixelBufferGetBytesPerRow(lab)
      let lp = CVPixelBufferGetBaseAddress(lab)!.assumingMemoryBound(to: UInt8.self)
      let v = Int(lp[min(lh - 1, Int(py * Double(lh))) * bpr + min(lw - 1, Int(px * Double(lw)))])
      CVPixelBufferUnlockBaseAddress(lab, .readOnly)
      if v > 0 { inst = IndexSet(integer: v) }
    }
    if let m = try? obs.generateScaledMaskForImage(forInstances: inst, from: h) {
      CVPixelBufferLockBaseAddress(m, .readOnly)
      let mw = CVPixelBufferGetWidth(m), mh = CVPixelBufferGetHeight(m), bpr = CVPixelBufferGetBytesPerRow(m)
      let base = CVPixelBufferGetBaseAddress(m)!
      let fmt = CVPixelBufferGetPixelFormatType(m)
      for y in 0..<min(H, mh) {
        for x in 0..<min(W, mw) {
          let v: Float = fmt == kCVPixelFormatType_OneComponent32Float
            ? base.advanced(by: y * bpr).assumingMemoryBound(to: Float.self)[x]
            : Float(base.advanced(by: y * bpr).assumingMemoryBound(to: UInt8.self)[x]) / 255
          out[y * W + x] = UInt8(max(0, min(255, v * 255 + 0.5)))
        }
      }
      CVPixelBufferUnlockBaseAddress(m, .readOnly)
    }
  }
  stdout.write(Data(out))
  n += 1
}
FileHandle.standardError.write("lift: \(n) frames\n".data(using: .utf8)!)
