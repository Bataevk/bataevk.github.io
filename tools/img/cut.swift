import Vision
import CoreImage
import Foundation
let a = CommandLine.arguments
let h = VNImageRequestHandler(url: URL(fileURLWithPath: a[1]))
let r = VNGenerateForegroundInstanceMaskRequest()
try h.perform([r])
let o = r.results!.first!
print("instances", o.allInstances.count)
let ctx = CIContext()
for i in o.allInstances {
  let m = try o.generateScaledMaskForImage(forInstances: IndexSet(integer: i), from: h)
  try ctx.writePNGRepresentation(of: CIImage(cvPixelBuffer: m), to: URL(fileURLWithPath: a[2] + "-\(i).png"), format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
}
