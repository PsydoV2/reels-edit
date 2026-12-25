// pmatte W H < bgra frames > gray frames: one person matte per frame (white = the person), Apple Vision, on device.
// Plain pipes on both sides on purpose: writing through the Mac's hardware video encoder can hang when other renders run.
import CoreImage
import Foundation
import Vision

let W = Int(CommandLine.arguments[1])!, H = Int(CommandLine.arguments[2])!, size = W * H * 4
let ctx = CIContext(options: [.workingColorSpace: NSNull()])
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
var gray = [UInt8](repeating: 0, count: W * H), px: CVPixelBuffer?
CVPixelBufferCreate(nil, W, H, kCVPixelFormatType_32BGRA, [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &px)
while true {
  var got = 0
  CVPixelBufferLockBaseAddress(px!, [])
  let base = CVPixelBufferGetBaseAddress(px!)!, rb = CVPixelBufferGetBytesPerRow(px!)
  for y in 0..<H { got += fread(base + y * rb, 1, W * 4, stdin) }
  CVPixelBufferUnlockBaseAddress(px!, [])
  if got < size { break }
  autoreleasepool {
    try! VNImageRequestHandler(cvPixelBuffer: px!, options: [:]).perform([req])
    let mask = req.results!.first!.pixelBuffer, m = CIImage(cvPixelBuffer: mask)
    ctx.render(m.transformed(by: CGAffineTransform(scaleX: CGFloat(W) / m.extent.width, y: CGFloat(H) / m.extent.height)),
               toBitmap: &gray, rowBytes: W, bounds: CGRect(x: 0, y: 0, width: W, height: H), format: .L8, colorSpace: nil)
  }
  fwrite(gray, 1, W * H, stdout)
}
fflush(stdout)
