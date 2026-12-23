import AVFoundation
// isolate <in.wav> <out.wav> [wet% = 100]: Apple's AUSoundIsolation (the ML voice isolation behind Final Cut's
// Voice Isolation), rendered offline with AVAudioEngine manual rendering. Prints the unit's parameters.
let a = CommandLine.arguments
let inF = try! AVAudioFile(forReading: URL(fileURLWithPath: a[1]))
let wet = a.count > 3 ? Float(a[3])! : 100
let fmt = inF.processingFormat
let engine = AVAudioEngine()
let player = AVAudioPlayerNode()
let desc = AudioComponentDescription(componentType: kAudioUnitType_Effect, componentSubType: 0x766f6973 /* vois */,
                                     componentManufacturer: kAudioUnitManufacturer_Apple, componentFlags: 0, componentFlagsMask: 0)
let fx = AVAudioUnitEffect(audioComponentDescription: desc)
engine.attach(player); engine.attach(fx)
engine.connect(player, to: fx, format: fmt)
engine.connect(fx, to: engine.mainMixerNode, format: fmt)
try! engine.enableManualRenderingMode(.offline, format: fmt, maximumFrameCount: 4096)
for p in fx.auAudioUnit.parameterTree?.allParameters ?? [] {
  print("param", p.address, p.identifier, p.displayName, p.minValue, p.maxValue, p.value)
  if p.displayName.lowercased().contains("mix") || p.identifier.lowercased().contains("mix") { p.value = wet }
}
try! engine.start()
player.scheduleFile(inF, at: nil)
player.play()
let out = try! AVAudioFile(forWriting: URL(fileURLWithPath: a[2]), settings: fmt.settings)
let buf = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: engine.manualRenderingMaximumFrameCount)!
let total = inF.length
while engine.manualRenderingSampleTime < total {
  let n = AVAudioFrameCount(min(Int64(buf.frameCapacity), total - engine.manualRenderingSampleTime))
  let st = try! engine.renderOffline(n, to: buf)
  if st == .success { try! out.write(from: buf) } else if st == .error { print("render error"); exit(1) }
}
print("done", total)
