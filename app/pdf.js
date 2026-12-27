// Turns one HTML document into an A4 PDF with the Mac's own web engine. Prints the number of pages.
// osascript -l JavaScript app/pdf.js IN.html OUT.pdf      (full paths)
ObjC.import("AppKit"); ObjC.import("WebKit"); ObjC.import("Quartz")

// The document can hold words from a job offer, so it gets no scripts and no internet.
const HEAD = `<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">
<style>
body { font: 10.5pt/1.4 "Helvetica Neue", Helvetica, sans-serif; color: #111; margin: 0 }
h1 { font-size: 21pt; line-height: 1.2; margin: 0 0 2pt }
h2 { font-size: 12pt; border-bottom: .5pt solid #999; padding-bottom: 2pt; margin: 14pt 0 5pt; break-after: avoid }
h3 { font-size: 10.5pt; margin: 8pt 0 0; break-after: avoid }
p, ul { margin: 3pt 0 } ul { padding-left: 14pt } li { break-inside: avoid }
a { color: inherit }
.letter p { margin: 9pt 0 }
</style>`

function run([source, target]) {
  $.NSApplication.sharedApplication
  const wait = seconds => $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(seconds))
  const text = $.NSString.stringWithContentsOfFileEncodingError(source, $.NSUTF8StringEncoding, null)
  if (text.isNil()) throw new Error("Cannot read " + source)
  $.NSFileManager.defaultManager.removeItemAtPathError(target, null)  // The wait below looks for a new file.
  const paper = $.NSMakeRect(0, 0, 595, 842)
  const setup = $.WKWebViewConfiguration.alloc.init
  setup.defaultWebpagePreferences.allowsContentJavaScript = false
  const view = $.WKWebView.alloc.initWithFrameConfiguration(paper, setup)
  view.loadHTMLStringBaseURL(HEAD + text.js, $())
  for (let i = 0; i < 100 && (i < 3 || view.loading); i++) wait(.1)
  wait(.3)
  const info = $.NSPrintInfo.alloc.init
  info.paperSize = paper.size
  info.topMargin = info.bottomMargin = info.leftMargin = info.rightMargin = 48
  info.jobDisposition = $.NSPrintSaveJob
  info.dictionary.setObjectForKey($.NSURL.fileURLWithPath(target), $.NSPrintJobSavingURL)
  const job = view.printOperationWithPrintInfo(info)
  job.showsPrintPanel = job.showsProgressPanel = false
  job.view.frame = paper  // Without a size, the web engine prints nothing.
  const hidden = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer(paper, 0, 2, false)
  job.runOperationModalForWindowDelegateDidRunSelectorContextInfo(hidden, $(), null, null)
  for (let i = 0; i < 100; i++) {
    wait(.1)
    const pdf = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(target))
    if (!pdf.isNil() && pdf.pageCount > 0) return String(pdf.pageCount)
  }
  throw new Error("No PDF was made")
}
