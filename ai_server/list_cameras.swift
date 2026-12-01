// OpenCV CAP_AVFOUNDATION과 같은 장치 열거 순서를 사용한다.
import AVFoundation
import Foundation
let names = AVCaptureDevice.devices(for: .video).map { $0.localizedName }
let data = try JSONSerialization.data(withJSONObject: names)
print(String(data: data, encoding: .utf8)!)
