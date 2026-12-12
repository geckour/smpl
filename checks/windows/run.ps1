# Windows での見え方の確認 (12-11 から。.github/workflows/windows-check.yml が windows-latest の Windows PowerShell 5.1 で走らせる)
# 1. リリースの ZIP を落として展開する (22 のファミリー)。extra\static\ があれば、その固定のフォントで上書きする
#    (12-12 から。リリース前のフォントを確かめるため。名前の欄を直した Thin・Light など)
#    variable のときは、extra\variable\ があれば、その可変フォントで上書きする (12-12 から)
# 2. Kind = static なら固定の 4 つの太さ、variable なら可変フォントを C:\Windows\Fonts に入れる (同じファミリー名なので、両方は入れない)。
#    extra\probes\ のフォント (確認用に名前を変えたフォント。12-12 から) も入れる
# 3. GDI が数えるファミリーとスタイル (Word などの古いアプリのフォントの一覧のもと) と、WPF が数えるファミリーと太さを書く → fonts-gdi.txt・fonts-wpf.txt
# 4. GDI と GDI+ と WPF で、見本の文 (texts.json) を描く → gdi.png (12-12 から)・gdiplus.png・wpf.png。
#    static で extra\compare.json があれば、そこに書いた行 (フォント名・太さ・大きさ・描き方・文) を GDI で並べて描く → gdi-compare.png (12-12 から)
# 5. static で -Browsers を付けたときだけ、ウェブフォント (WOFF2) で見本のページを作り、Chrome・Edge・Firefox で開いた絵を撮る → chrome.png・edge.png・firefox.png
# このファイルは BOM 付きの UTF-8 で保存する (Windows PowerShell 5.1 は BOM のない UTF-8 を読み違える)
param([string]$Kind = 'static', [string]$Version = '1.100', [switch]$Browsers)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$dl = Join-Path $root 'dl'
$out = Join-Path $root "out\$Kind"
New-Item -ItemType Directory -Force -Path $dl, $out | Out-Null
$families = @('JP', 'KR', 'SC', 'TC', 'HK', 'Thai', 'ThaiLooped', 'Lao', 'LaoLooped', 'Bengali', 'Devanagari', 'Gujarati', 'Gurmukhi',
              'Tamil', 'Telugu', 'Kannada', 'Malayalam', 'Oriya', 'Sinhala', 'Myanmar', 'Khmer', 'Arabic')
$texts = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $PSScriptRoot 'texts.json') | ConvertFrom-Json
$shown = @($texts.PSObject.Properties | ForEach-Object { $_.Name })  # 絵に描くファミリー
function Family-Name($f) { 'smpl ' + ($f -replace 'Looped$', ' Looped') }
function Log($message) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $message) }

# 1. 落として展開する
Add-Type -AssemblyName System.IO.Compression.FileSystem
foreach ($f in $families) {
    $zip = Join-Path $dl "smpl$f-$Version.zip"
    if (-not (Test-Path -LiteralPath $zip)) {
        Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/geckour/smpl/releases/download/v$Version/smpl$f-$Version.zip" -OutFile $zip
    }
    if (-not (Test-Path -LiteralPath (Join-Path $dl "smpl$f"))) {
        [IO.Compression.ZipFile]::ExtractToDirectory($zip, $dl)
    }
}
Log "downloaded $($families.Count) families"
$extra = Join-Path $root 'extra'
$replaced = @()
if (Test-Path -LiteralPath (Join-Path $extra 'static')) {
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $extra 'static') -Filter '*.ttf') {
        $stem = $file.BaseName -replace '-[A-Za-z]+$', ''
        $target = Join-Path $dl "$stem\static\$($file.Name)"
        if (Test-Path -LiteralPath $target) { [IO.File]::Copy($file.FullName, $target, $true); $replaced += $file.Name }
        else { Log "no $target" }
    }
}
if ($Kind -ne 'static' -and (Test-Path -LiteralPath (Join-Path $extra 'variable'))) {
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $extra 'variable') -Filter '*.ttf') {
        $stem = $file.BaseName -replace '\[.*$', ''
        $target = Join-Path $dl "$stem\$($file.Name)"
        if (Test-Path -LiteralPath $target) { [IO.File]::Copy($file.FullName, $target, $true); $replaced += $file.Name }
        else { Log "no $target" }
    }
}
$replaced | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'replaced.txt')
Log "replaced $($replaced.Count) fonts from extra"

# GDI: フォントを入れる・入れたことを知らせる・ファミリーとスタイルを数える
Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class GdiFonts {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct LOGFONT {
        public int lfHeight, lfWidth, lfEscapement, lfOrientation, lfWeight;
        public byte lfItalic, lfUnderline, lfStrikeOut, lfCharSet, lfOutPrecision, lfClipPrecision, lfQuality, lfPitchAndFamily;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string lfFaceName;
    }
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct ENUMLOGFONTEX {
        public LOGFONT elfLogFont;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)] public string elfFullName;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string elfStyle;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string elfScript;
    }
    public delegate int EnumProc(ref ENUMLOGFONTEX e, IntPtr metrics, uint fontType, IntPtr lParam);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] static extern int EnumFontFamiliesEx(IntPtr hdc, ref LOGFONT lf, EnumProc proc, IntPtr lParam, uint flags);
    [DllImport("user32.dll")] static extern IntPtr GetDC(IntPtr hwnd);
    [DllImport("user32.dll")] static extern int ReleaseDC(IntPtr hwnd, IntPtr hdc);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResourceEx(string path, uint flags, IntPtr reserved);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr hwnd, uint msg, IntPtr wParam, IntPtr lParam, uint flags, uint timeout, out IntPtr result);
    public static void Broadcast() { IntPtr r; SendMessageTimeout((IntPtr)0xffff, 0x001D, IntPtr.Zero, IntPtr.Zero, 2, 5000, out r); }
    // GDI で描く (Word などの GDI のアプリと同じく、フォント名と太さで CreateFont する)。選ばれたフォント名と太さを返す
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct TEXTMETRIC {
        public int tmHeight, tmAscent, tmDescent, tmInternalLeading, tmExternalLeading, tmAveCharWidth, tmMaxCharWidth, tmWeight, tmOverhang, tmDigitizedAspectX, tmDigitizedAspectY;
        public char tmFirstChar, tmLastChar, tmDefaultChar, tmBreakChar;
        public byte tmItalic, tmUnderlined, tmStruckOut, tmPitchAndFamily, tmCharSet;
    }
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateFontW(int h, int w, int esc, int ori, int weight, uint italic, uint underline, uint strike, uint charset, uint outPrecision, uint clipPrecision, uint quality, uint pitchAndFamily, string face);
    [DllImport("gdi32.dll")] static extern IntPtr SelectObject(IntPtr hdc, IntPtr obj);
    [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr obj);
    [DllImport("gdi32.dll")] static extern int SetBkMode(IntPtr hdc, int mode);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] static extern bool TextOutW(IntPtr hdc, int x, int y, string text, int length);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] static extern int GetTextFaceW(IntPtr hdc, int count, System.Text.StringBuilder face);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)] static extern bool GetTextMetricsW(IntPtr hdc, out TEXTMETRIC tm);
    public static string Draw(IntPtr hdc, string face, int weight, int px, int x, int y, string text) {
        return Draw(hdc, face, weight, px, x, y, text, 5);
    }
    // quality: 3 = NONANTIALIASED (白黒)・4 = ANTIALIASED (グレースケール)・5 = CLEARTYPE
    public static string Draw(IntPtr hdc, string face, int weight, int px, int x, int y, string text, int quality) {
        IntPtr font = CreateFontW(-px, 0, 0, 0, weight, 0, 0, 0, 1, 0, 0, (uint)quality, 0, face);  // DEFAULT_CHARSET
        IntPtr old = SelectObject(hdc, font);
        SetBkMode(hdc, 1);
        TextOutW(hdc, x, y, text, text.Length);
        System.Text.StringBuilder selected = new System.Text.StringBuilder(64);
        GetTextFaceW(hdc, 64, selected);
        TEXTMETRIC tm; GetTextMetricsW(hdc, out tm);
        SelectObject(hdc, old); DeleteObject(font);
        return selected.ToString() + " " + tm.tmWeight;
    }
    public static List<string> List(string prefix) {
        List<string> faces = new List<string>();
        List<string> rows = new List<string>();
        IntPtr hdc = GetDC(IntPtr.Zero);
        try {
            LOGFONT all = new LOGFONT(); all.lfCharSet = 1; all.lfFaceName = "";
            EnumProc collect = delegate(ref ENUMLOGFONTEX e, IntPtr m, uint t, IntPtr p) {
                string face = e.elfLogFont.lfFaceName;
                if (face.StartsWith(prefix) && !faces.Contains(face)) faces.Add(face);
                return 1;
            };
            EnumFontFamiliesEx(hdc, ref all, collect, IntPtr.Zero, 0);
            faces.Sort();
            foreach (string face in faces) {
                LOGFONT one = new LOGFONT(); one.lfCharSet = 1; one.lfFaceName = face;
                EnumProc each = delegate(ref ENUMLOGFONTEX e, IntPtr m, uint t, IntPtr p) {
                    string row = string.Format("{0} | style: {1} | full: {2} | weight: {3} | italic: {4}",
                        e.elfLogFont.lfFaceName, e.elfStyle, e.elfFullName, e.elfLogFont.lfWeight, e.elfLogFont.lfItalic);
                    if (!rows.Contains(row)) rows.Add(row);
                    return 1;
                };
                EnumFontFamiliesEx(hdc, ref one, each, IntPtr.Zero, 0);
            }
        } finally { ReleaseDC(IntPtr.Zero, hdc); }
        return rows;
    }
}
'@

# 2. 入れる
$fontsDir = Join-Path $env:WINDIR 'Fonts'
$registry = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts'
$installed = @()
foreach ($f in $families) {
    $dir = Join-Path $dl "smpl$f"
    if ($Kind -eq 'static') { $files = Get-ChildItem -LiteralPath (Join-Path $dir 'static') -Filter '*.ttf' }
    else { $files = Get-ChildItem -LiteralPath $dir -Filter '*.ttf' }
    foreach ($file in $files) {
        $target = Join-Path $fontsDir $file.Name
        [IO.File]::Copy($file.FullName, $target, $true)
        New-ItemProperty -Path $registry -Name "$($file.BaseName) (TrueType)" -Value $file.Name -PropertyType String -Force | Out-Null
        $added = [GdiFonts]::AddFontResourceEx($target, 0, [IntPtr]::Zero)
        $installed += "$($file.Name) -> AddFontResourceEx $added"
    }
}
if (Test-Path -LiteralPath (Join-Path $extra 'probes')) {
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $extra 'probes') -Filter '*.ttf') {
        $target = Join-Path $fontsDir $file.Name
        [IO.File]::Copy($file.FullName, $target, $true)
        New-ItemProperty -Path $registry -Name "$($file.BaseName) (TrueType)" -Value $file.Name -PropertyType String -Force | Out-Null
        $added = [GdiFonts]::AddFontResourceEx($target, 0, [IntPtr]::Zero)
        $installed += "$($file.Name) -> AddFontResourceEx $added"
    }
}
[GdiFonts]::Broadcast()
$installed | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'installed.txt')
Log "installed $($installed.Count) files ($Kind)"

# 3. 数える
$gdi = [GdiFonts]::List('smpl')
$gdi | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'fonts-gdi.txt')
Log "GDI: $($gdi.Count) faces"
Add-Type -AssemblyName PresentationCore, PresentationFramework, WindowsBase
$wpf = foreach ($family in [System.Windows.Media.Fonts]::SystemFontFamilies) {
    if ($family.Source -like 'smpl*') {
        $faces = foreach ($face in $family.FamilyTypefaces) { '{0}/{1}/{2}' -f $face.Weight, $face.Style, (($face.AdjustedFaceNames.Values) -join ',') }
        '{0} | {1}' -f $family.Source, ($faces -join '; ')
    }
}
$wpf | Sort-Object | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'fonts-wpf.txt')
Log "WPF: $(@($wpf).Count) families"

# 4. GDI と GDI+ と WPF で描く
Add-Type -AssemblyName System.Drawing
# GDI: Word などの GDI のアプリと同じく、フォント名と太さで頼む。選ばれたフォント名と太さも書く → gdi.png・gdi.txt
$grows = @()
foreach ($f in $shown) {
    $name = Family-Name $f
    foreach ($px in 16, 32) {
        foreach ($w in 100, 300, 400, 700) { $grows += @{ face = $name; weight = $w; px = $px; text = $texts.$f } }
        $grows += @{ face = "$name Thin"; weight = 400; px = $px; text = $texts.$f }
        $grows += @{ face = "$name Light"; weight = 400; px = $px; text = $texts.$f }
    }
}
$width = 1700
$gheight = 20 + ($grows | ForEach-Object { [Math]::Max(28, [int]($_.px * 1.7)) } | Measure-Object -Sum).Sum
$bitmap = New-Object System.Drawing.Bitmap($width, $gheight, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)  # GDI は透明度を書かないので 24 ビット
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.Clear([System.Drawing.Color]::White)
$labelFont = New-Object System.Drawing.Font('Segoe UI', 12, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$y = 10
$glabels = @()
foreach ($row in $grows) {
    $hdc = $graphics.GetHdc()
    $selected = [GdiFonts]::Draw($hdc, $row.face, $row.weight, $row.px, 470, $y, $row.text)
    $graphics.ReleaseHdc($hdc)
    $label = '{0} / {1} / {2}px -> {3}' -f $row.face, $row.weight, $row.px, $selected
    $graphics.DrawString($label, $labelFont, [System.Drawing.Brushes]::Gray, 8, $y + 2)
    $glabels += $label
    $y += [Math]::Max(28, [int]($row.px * 1.7))
}
$bitmap.Save((Join-Path $out 'gdi.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose(); $bitmap.Dispose()
$glabels | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'gdi.txt')
Log 'drew gdi.png'

# GDI で、前と今のフォントなどを並べて描く (12-12 から。gasp・prep と、usWinAscent・usWinDescent の直しを確かめるため) → gdi-compare.png・gdi-compare.txt
$compareFile = Join-Path $extra 'compare.json'
if ($Kind -eq 'static' -and (Test-Path -LiteralPath $compareFile)) {
    $qualities = @{ 3 = 'mono'; 4 = 'gray'; 5 = 'cleartype' }
    $crows = @()
    foreach ($g in (Get-Content -Raw -Encoding UTF8 -LiteralPath $compareFile | ConvertFrom-Json)) {
        foreach ($q in $g.quality) { foreach ($px in $g.px) { foreach ($face in $g.faces) {
            $crows += @{ face = $face; weight = $g.weight; px = $px; quality = $q; text = $g.text }
        } } }
    }
    $cheight = 20 + ($crows | ForEach-Object { [Math]::Max(22, [int]($_.px * 1.7)) } | Measure-Object -Sum).Sum
    $bitmap = New-Object System.Drawing.Bitmap($width, $cheight, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([System.Drawing.Color]::White)
    $y = 10
    $clabels = @()
    foreach ($row in $crows) {
        $hdc = $graphics.GetHdc()
        $selected = [GdiFonts]::Draw($hdc, $row.face, $row.weight, $row.px, 470, $y, $row.text, $row.quality)
        $graphics.ReleaseHdc($hdc)
        $label = '{0} / {1} / {2}px / {3} -> {4}' -f $row.face, $row.weight, $row.px, $qualities[[int]$row.quality], $selected
        $graphics.DrawString($label, $labelFont, [System.Drawing.Brushes]::Gray, 8, $y + 2)
        $clabels += $label
        $y += [Math]::Max(22, [int]($row.px * 1.7))
    }
    $bitmap.Save((Join-Path $out 'gdi-compare.png'), [System.Drawing.Imaging.ImageFormat]::Png)
    $graphics.Dispose(); $bitmap.Dispose()
    $clabels | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $out 'gdi-compare.txt')
    Log 'drew gdi-compare.png'
}

$rows = @()
foreach ($f in $shown) {
    $name = Family-Name $f
    foreach ($px in 16, 32) {
        # GDI+ は名前の欄の 1 番 (と 2 番) でフォントを探す。Thin・Light は「smpl JP Thin」のような名前でも頼んでみる
        $rows += @{ family = $name; style = 'Regular'; px = $px; text = $texts.$f }
        $rows += @{ family = $name; style = 'Bold'; px = $px; text = $texts.$f }
        $rows += @{ family = "$name Thin"; style = 'Regular'; px = $px; text = $texts.$f }
        $rows += @{ family = "$name Light"; style = 'Regular'; px = $px; text = $texts.$f }
    }
}
$width = 1700
$height = 20 + ($rows | ForEach-Object { [Math]::Max(28, [int]($_.px * 1.7)) } | Measure-Object -Sum).Sum
$bitmap = New-Object System.Drawing.Bitmap $width, $height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.Clear([System.Drawing.Color]::White)
$graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
$labelFont = New-Object System.Drawing.Font('Segoe UI', 12, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$y = 10
foreach ($row in $rows) {
    $font = New-Object System.Drawing.Font($row.family, [single]$row.px, [System.Drawing.FontStyle]$row.style, [System.Drawing.GraphicsUnit]::Pixel)
    $label = '{0} / {1} / {2}px -> {3} {4}' -f $row.family, $row.style, $row.px, $font.Name, $font.Style
    $graphics.DrawString($label, $labelFont, [System.Drawing.Brushes]::Gray, 8, $y + 2)
    $graphics.DrawString($row.text, $font, [System.Drawing.Brushes]::Black, 470, $y)
    $font.Dispose()
    $y += [Math]::Max(28, [int]($row.px * 1.7))
}
$bitmap.Save((Join-Path $out 'gdiplus.png'), [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose(); $bitmap.Dispose()
Log 'drew gdiplus.png'

$weights = @(('Thin', [System.Windows.FontWeights]::Thin), ('Light', [System.Windows.FontWeights]::Light),
             ('Regular', [System.Windows.FontWeights]::Normal), ('Bold', [System.Windows.FontWeights]::Bold))
$wrows = @()
foreach ($f in $shown) { foreach ($px in 16, 32) { foreach ($w in $weights) { $wrows += @{ family = (Family-Name $f); weight = $w; px = $px; text = $texts.$f } } } }
$wheight = 20 + ($wrows | ForEach-Object { [Math]::Max(28, [int]($_.px * 1.7)) } | Measure-Object -Sum).Sum
$visual = New-Object System.Windows.Media.DrawingVisual
$context = $visual.RenderOpen()
$context.DrawRectangle([System.Windows.Media.Brushes]::White, $null, (New-Object System.Windows.Rect 0, 0, $width, $wheight))
$culture = [Globalization.CultureInfo]::InvariantCulture
$labelFace = New-Object System.Windows.Media.Typeface 'Segoe UI'
$y = 10
foreach ($row in $wrows) {
    $face = New-Object System.Windows.Media.Typeface((New-Object System.Windows.Media.FontFamily $row.family), [System.Windows.FontStyles]::Normal, $row.weight[1], [System.Windows.FontStretches]::Normal)
    $glyphs = $null
    $resolved = if ($face.TryGetGlyphTypeface([ref]$glyphs)) { '{0} {1}' -f (($glyphs.Win32FamilyNames.Values) -join ','), $glyphs.Weight } else { 'not found' }
    $label = New-Object System.Windows.Media.FormattedText(('{0} / {1} / {2}px -> {3}' -f $row.family, $row.weight[0], $row.px, $resolved), $culture,
        [System.Windows.FlowDirection]::LeftToRight, $labelFace, 12, [System.Windows.Media.Brushes]::Gray)
    $context.DrawText($label, (New-Object System.Windows.Point 8, ($y + 2)))
    $text = New-Object System.Windows.Media.FormattedText($row.text, $culture, [System.Windows.FlowDirection]::LeftToRight, $face, $row.px, [System.Windows.Media.Brushes]::Black)
    $context.DrawText($text, (New-Object System.Windows.Point 470, $y))
    $y += [Math]::Max(28, [int]($row.px * 1.7))
}
$context.Close()
$render = New-Object System.Windows.Media.Imaging.RenderTargetBitmap $width, $wheight, 96, 96, ([System.Windows.Media.PixelFormats]::Pbgra32)
$render.Render($visual)
$encoder = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
$encoder.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($render))
$stream = [IO.File]::Create((Join-Path $out 'wpf.png'))
$encoder.Save($stream); $stream.Close()
Log 'drew wpf.png'

if ($Kind -ne 'static' -or -not $Browsers) { Log 'done'; exit 0 }

# 5. ブラウザ: ウェブフォントの見本のページを作り、手元の HTTP サーバー越しに開いて撮る (file:// ではフォントの読み込みを断るブラウザがあるため)
$css = New-Object System.Text.StringBuilder
$body = New-Object System.Text.StringBuilder
$statics = @(('Thin', 100), ('Light', 300), ('Regular', 400), ('Bold', 700))
foreach ($f in $shown) {
    $stem = "smpl$f"
    [void]$css.AppendLine("@font-face{font-family:'VF-$f';src:url('/dl/$stem/webfonts/$stem%5Bwght%5D.woff2') format('woff2');font-weight:100 700;font-display:block}")
    foreach ($s in $statics) {
        [void]$css.AppendLine("@font-face{font-family:'ST-$f';src:url('/dl/$stem/webfonts/$stem-$($s[0]).woff2') format('woff2');font-weight:$($s[1]);font-display:block}")
    }
    $text = [System.Net.WebUtility]::HtmlEncode($texts.$f)
    [void]$body.AppendLine("<h2>$(Family-Name $f)</h2>")
    foreach ($w in 100, 200, 300, 400, 700) { [void]$body.AppendLine("<p style=`"font:$w 32px 'VF-$f'`"><span class=l>variable $w / 32px</span>$text</p>") }
    foreach ($w in 100, 300, 400) { [void]$body.AppendLine("<p style=`"font:$w 16px 'VF-$f'`"><span class=l>variable $w / 16px</span>$text</p>") }
    foreach ($s in $statics) { [void]$body.AppendLine("<p style=`"font:$($s[1]) 16px 'ST-$f'`"><span class=l>static $($s[0]) / 16px</span>$text</p>") }
}
$html = "<!doctype html><html><head><meta charset=utf-8><style>$($css.ToString())body{margin:12px;background:#fff;color:#000}h2{font:600 15px 'Segoe UI';margin:14px 0 4px;color:#333}p{margin:2px 0;white-space:nowrap}.l{display:inline-block;width:190px;font:12px 'Segoe UI';color:#888;vertical-align:middle}</style></head><body>$($body.ToString())</body></html>"
[IO.File]::WriteAllText((Join-Path $root 'specimen.html'), $html, (New-Object System.Text.UTF8Encoding $false))
$server = Start-Process -FilePath 'python' -ArgumentList '-m', 'http.server', '8765', '--bind', '127.0.0.1', '--directory', "`"$root`"" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 3
$url = 'http://127.0.0.1:8765/specimen.html'
$size = '1400,4400'
$browsers = @(
    @{ name = 'chrome'; path = 'C:\Program Files\Google\Chrome\Application\chrome.exe' },
    @{ name = 'edge'; path = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' }
)
foreach ($b in $browsers) {
    if (-not (Test-Path -LiteralPath $b.path)) { Log "$($b.name): not found"; continue }
    $shot = Join-Path $out "$($b.name).png"
    $userDir = Join-Path $env:RUNNER_TEMP "profile-$($b.name)"
    $p = Start-Process -FilePath $b.path -PassThru -ArgumentList @('--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
        "--user-data-dir=`"$userDir`"", "--window-size=$size", '--virtual-time-budget=20000', "--screenshot=`"$shot`"", $url)
    if (-not $p.WaitForExit(120000)) { $p.Kill(); Log "$($b.name): timed out" } else { Log "$($b.name): $(Test-Path -LiteralPath $shot)" }
}
$firefox = 'C:\Program Files\Mozilla Firefox\firefox.exe'
if (Test-Path -LiteralPath $firefox) {
    $shot = Join-Path $out 'firefox.png'
    $userDir = Join-Path $env:RUNNER_TEMP 'profile-firefox'
    New-Item -ItemType Directory -Force -Path $userDir | Out-Null
    $p = Start-Process -FilePath $firefox -PassThru -ArgumentList @('--headless', '-no-remote', '-profile', "`"$userDir`"", "--window-size=$size", '--screenshot', "`"$shot`"", $url)
    if (-not $p.WaitForExit(180000)) { $p.Kill(); Log 'firefox: timed out' } else { Log "firefox: $(Test-Path -LiteralPath $shot)" }
} else { Log 'firefox: not found' }
Stop-Process -Id $server.Id -Force
Copy-Item -LiteralPath (Join-Path $root 'specimen.html') -Destination $out
Log 'done'
