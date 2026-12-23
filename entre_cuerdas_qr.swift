// Genera el QR sin guardar el enlace ni la imagen en disco.
import CoreImage
import Foundation

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(EXIT_FAILURE)
}

guard let link = readLine(), !link.isEmpty else {
    fail("Falta el enlace de acceso.")
}
guard let generator = CIFilter(name: "CIQRCodeGenerator") else {
    fail("El generador de códigos QR de macOS no está disponible.")
}
generator.setValue(Data(link.utf8), forKey: "inputMessage")
generator.setValue("M", forKey: "inputCorrectionLevel")
guard let code = generator.outputImage else {
    fail("No se pudo codificar el enlace.")
}

// Margen blanco de cinco módulos y ampliación entera sin suavizar los bordes.
let white = CIImage(color: .white).cropped(to: code.extent.insetBy(dx: -5, dy: -5))
let image = code.composited(over: white).samplingNearest()
    .transformed(by: CGAffineTransform(scaleX: 12, y: 12))
let context = CIContext(options: [.useSoftwareRenderer: true])
guard let rgb = CGColorSpace(name: CGColorSpace.sRGB),
      let png = context.pngRepresentation(of: image, format: .RGBA8, colorSpace: rgb) else {
    fail("No se pudo generar la imagen del código QR.")
}
do {
    try FileHandle.standardOutput.write(contentsOf: png)
} catch {
    fail("No se pudo entregar la imagen del código QR.")
}
