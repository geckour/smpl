// 線の文字の可変フォントを、Mac の文字描画 (Core Text) で、wght を変えて描く (重なったままの輪郭が、Mac で継ぎ目なく塗られるかを見る)
// 小さい字 (12・16・24 点) と大きい字を、暗い背景に白で描く → <出力>.png
// 使い方: swiftc -O tools/coretext_specimen.swift -o build/coretext-specimen &&
//         build/coretext-specimen 'build/PlaboLineDraftJP[wght].ttf' build/variable-coretext.png
import CoreGraphics
import CoreText
import Foundation
import ImageIO
import UniformTypeIdentifiers

let arguments = CommandLine.arguments
let source = URL(fileURLWithPath: arguments[1])
let output = URL(fileURLWithPath: arguments[2])
let width = 1500
let height = 1130
let context = CGContext(
    data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
    space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
)!
context.setFillColor(CGColor(red: 14 / 255, green: 18 / 255, blue: 32 / 255, alpha: 1))
context.fill(CGRect(x: 0, y: 0, width: width, height: height))

let descriptors = CTFontManagerCreateFontDescriptorsFromURL(source as CFURL) as! [CTFontDescriptor]
let wght = 0x7767_6874  // 'wght'

func font(_ weight: Double, _ size: CGFloat) -> CTFont {
    let descriptor = CTFontDescriptorCreateCopyWithAttributes(
        descriptors[0], [kCTFontVariationAttribute: [wght: weight]] as CFDictionary
    )
    return CTFontCreateWithFontDescriptor(descriptor, size, nil)
}

let label = CTFontCreateWithName("HiraginoSans-W3" as CFString, 18, nil)
var top: CGFloat = 30  // 上からの位置 (CoreGraphics は下が原点なので、描くときに変える)

func draw(_ text: String, _ font: CTFont, x: CGFloat, color: CGColor) {
    let attributes: [NSAttributedString.Key: Any] = [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): color,
    ]
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: attributes))
    context.textPosition = CGPoint(x: x, y: CGFloat(height) - top - CTFontGetAscent(font))
    CTLineDraw(line, context)
}

let white = CGColor(red: 1, green: 1, blue: 1, alpha: 1)
let gray = CGColor(red: 140 / 255, green: 150 / 255, blue: 170 / 255, alpha: 1)
let sample = "Aa Rg & あア 永東京 研究所の植物に水をやる"
for size in [12, 16, 24] as [CGFloat] {
    for weight in [300.0, 450.0, 700.0] {
        draw("\(Int(size))pt wght \(Int(weight))", label, x: 30, color: gray)
        draw(sample, font(weight, size), x: 230, color: white)
        top += max(size * 1.6, 26)
    }
    top += 10
}
top += 20
for weight in [300.0, 400.0, 500.0, 600.0, 700.0] {
    draw("wght \(Int(weight))", label, x: 30, color: gray)
    draw(sample, font(weight, 44), x: 170, color: white)
    top += 70
}
top += 20
for weight in [300.0, 700.0] {
    draw("wght \(Int(weight))", label, x: 30, color: gray)
    draw("永東京 Wx 必", font(weight, 150), x: 170, color: white)
    top += 200
}

let destination = CGImageDestinationCreateWithURL(output as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destination, context.makeImage()!, nil)
CGImageDestinationFinalize(destination)
print("wrote \(output.path)")
