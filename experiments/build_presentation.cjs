const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');

const runtimeModules = process.env.RUNTIME_NODE_MODULES || process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
const load = runtimeModules ? createRequire(path.join(runtimeModules, '__runtime__.cjs')) : require;
const PptxGenJS = load('pptxgenjs');
const JSZip = load('jszip');
const evidence = path.join(__dirname, 'evidence');
const [solar, textCase] = JSON.parse(fs.readFileSync(path.join(evidence, 'results.json'), 'utf8'));
const output = process.argv[2] || path.join(__dirname, '..', 'teslim', 'Python-Kod-Kalitesi-Sunum.pptx');

const deck = new PptxGenJS();
deck.layout = 'LAYOUT_WIDE';
deck.lang = 'tr-TR';
deck.title = 'Python Kod Kalitesi Analiz Aracı';
deck.subject = 'YZM 4313 · Yazılım kalitesi ve ölçümü';
deck.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial', lang: 'tr-TR' };

const C = { ink: '143234', cream: 'F5F6EE', moss: '287255', light: 'ABD37B',
  muted: '4E6562', border: 'C7D4C7', white: 'FFFEF8', pale: 'E2EEE0', dim: 'C7D9D0' };
const WIDTH = 13.333333;
const X = 0.85;

function text(slide, value, x, y, w, h, opts = {}) {
  slide.addText(String(value), { x, y, w, h, fontFace: 'Arial', margin: 0, fontSize: 20,
    color: C.ink, valign: 'mid', lang: 'tr-TR', ...opts });
}

function rect(slide, x, y, w, h, fill, stroke = fill) {
  slide.addShape(deck.ShapeType.rect, { x, y, w, h, line: { color: stroke, width: 0.8 }, fill: { color: fill } });
}

function line(slide, x1, y1, x2, y2, color = C.border, width = 0.9) {
  slide.addShape(deck.ShapeType.line, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color, width } });
}

function body(title, subtitle) {
  const slide = deck.addSlide();
  slide.background = { color: C.cream };
  text(slide, title, X, 0.60, 11.65, 0.65, { fontSize: 34, bold: true });
  text(slide, subtitle, X, 1.31, 11.65, 0.54, { fontSize: 18, color: C.muted, valign: 'top' });
  return slide;
}

function code(slide, source, x, y, w, h, size = 15) {
  rect(slide, x, y, w, h, C.ink);
  text(slide, source, x + 0.24, y + 0.2, w - 0.48, h - 0.4,
    { fontFace: 'Consolas', fontSize: size, color: C.cream, valign: 'mid', breakLine: false });
}

function compareValue(slide, title, before, after, x, y, w, unit = '') {
  text(slide, title, x, y, w, 0.32, { fontSize: 15, color: C.muted, bold: true });
  text(slide, `${before} → ${after}${unit}`, x, y + 0.35, w, 0.59, { fontSize: 34, bold: true, color: C.moss });
}

function resultNotes(caseData, context) {
  return `${context}\nKaynak commit: ${caseData.commit}.\nTarama kapsamı: ${caseData.scan_root}.\nDeney kayıtları: experiments/evidence/${caseData.project}/.`;
}

// 1 · Cover
{
  const slide = deck.addSlide();
  slide.background = { color: C.ink };
  text(slide, 'YZM 4313   /   Yazılım Kalitesi', X, 0.83, 8, 0.35,
    { fontSize: 17, color: C.light, bold: true });
  text(slide, 'Python Kod Kalitesi\nAnaliz Aracı', X, 1.67, 9.2, 2.15,
    { fontSize: 51, color: C.cream, bold: true });
  text(slide, 'İki gerçek Python projesinde\nrefaktörün etkisini ölçme', X, 4.30, 8.1, 1.01,
    { fontSize: 24, color: C.dim });
  line(slide, 10.2, 2.2, 10.2, 5.35, C.light, 1.5);
  line(slide, 10.2, 2.75, 12.03, 2.75, C.light, 1.5);
  line(slide, 10.2, 3.75, 11.45, 3.75, C.light, 1.5);
  line(slide, 10.2, 4.75, 12.03, 4.75, C.light, 1.5);
  for (const [x, y] of [[10.12, 2.12], [11.96, 2.67], [11.37, 3.67], [11.96, 4.67]]) {
    rect(slide, x, y, 0.15, 0.15, C.light);
  }
  text(slide, 'Profesyonel Yazılım Mühendisliği Uygulamaları', X, 6.63, 9.6, 0.33,
    { fontSize: 13, color: C.dim });
  slide.addNotes('Dersin dördüncü başlığındaki yazılım ölçüm araçları kapsamında bir araç geliştirdik. ' +
    'Önce ölçüm yöntemini anlatacağım. Ardından SunTech Çatı Radarı ve Dijital Asistan deneylerini göstereceğim.');
}

// 2 · Research question
{
  const slide = body('Bir refaktörün etkisini nasıl ölçeriz?',
    'Aynı fonksiyonu iki sürümde ölçüp aynı testleri iki kez çalıştırdık.');
  line(slide, 6.62, 2.29, 6.62, 5.78);
  text(slide, 'Yapısal değişim', X, 2.65, 5.3, 0.47, { fontSize: 26, bold: true });
  text(slide, 'Dallanma puanı ve fiziksel satır aralığı ne kadar değişti?', X, 3.29, 5.1, 1.23,
    { fontSize: 27, valign: 'top' });
  text(slide, 'Davranış kontrolü', 7.04, 2.65, 5.3, 0.47, { fontSize: 26, bold: true });
  text(slide, 'Aynı testler iki sürümde de geçiyor mu?', 7.04, 3.29, 5.05, 1.23,
    { fontSize: 27, valign: 'top' });
  text(slide, 'İnceleme birimi · Python fonksiyonu veya metodu', X, 6.42, 11.1, 0.36,
    { fontSize: 16, color: C.muted });
  slide.addNotes('Puan yapısal bir ölçümdür. Testler davranışı yalnızca kapsadıkları senaryolar için kontrol eder. ' +
    'Git commit’ini, tarama kapsamını ve test girdilerini sabit tutarak her vakayı kendi içinde karşılaştırdık.');
}

// 3 · Metric definition
{
  const slide = body('İki metrik, iki farklı ölçüm', 'Dallanma puanı kararları, fiziksel satır aralığı kodun kapladığı alanı gösterir.');
  code(slide, 'def uygun(a, b):\n    if a and b:\n        return True\n    return False', X, 2.29, 5.64, 2.65, 21);
  text(slide, 'Dallanma puanı   3', 7.02, 2.37, 5.3, 0.56, { fontSize: 28, bold: true });
  text(slide, '1 başlangıç + 1 if + 1 and', 7.02, 3.03, 5.3, 0.45, { fontSize: 21 });
  text(slide, 'Fiziksel satır aralığı   4', 7.02, 4.13, 5.35, 0.53, { fontSize: 27, bold: true });
  text(slide, 'Son satır − ilk satır + 1', 7.02, 4.76, 5.2, 0.45, { fontSize: 21 });
  text(slide, 'Rapor eşikleri · Dallanma puanı ≥ 10 veya fiziksel aralık ≥ 50 satır', X, 6.38, 11.7, 0.42,
    { fontSize: 17, color: C.muted });
  slide.addNotes('Dallanma puanı McCabe yaklaşımından esinlenen, bu araca özgü bir AST sayım kuralıdır. ' +
    'Eşikler rapor için seçilmiş varsayımlardır. Fiziksel aralık fonksiyon gövdesindeki boş satır ve yorumları da kapsar. ' +
    'Kaynaklar: https://docs.python.org/3.12/library/ast.html ve NIST SP 500-235.');
}

// 4 · Architecture
{
  const slide = body('Kaynak koddan karşılaştırma raporuna',
    'Araç Python kaynak metnini okur ve fonksiyon düzeyinde ölçüm üretir.');
  const stages = [
    ['Python kaynağı', 'Dosya veya klasör'], ['AST', 'Sözdizimi ağacı'],
    ['Metrik', 'Fonksiyon bazında'], ['Rapor', 'JSON ve HTML'],
  ];
  for (const [i, [heading, sub]] of stages.entries()) {
    const x = X + i * 3.02;
    rect(slide, x, 2.45, 2.55, 1.6, i === 3 ? C.ink : C.pale);
    text(slide, heading, x + 0.16, 2.79, 2.23, 0.43,
      { fontSize: 21, bold: true, color: i === 3 ? C.cream : C.ink });
    text(slide, sub, x + 0.16, 3.30, 2.23, 0.31,
      { fontSize: 15, color: i === 3 ? C.dim : C.muted });
    if (i !== 3) text(slide, '›', x + 2.63, 2.81, 0.29, 0.6, { fontSize: 30, color: C.moss, align: 'center' });
  }
  line(slide, X, 5.03, 12.48, 5.03);
  text(slide, 'Sürümler nasıl eşleşir?', X, 5.27, 5.2, 0.45, { fontSize: 23, bold: true });
  text(slide, 'Göreli dosya yolu ve nitelikli fonksiyon adıyla.', X, 5.82, 11.6, 0.44,
    { fontSize: 21, color: C.muted });
  slide.addNotes('scan komutu hem HTML hem JSON üretir. compare komutu iki tarama JSON’unu okur. ' +
    'Kod çalıştırılmadan analiz edilir. Taşınan işlevler ekleme veya kaldırma olarak görünür. Kısmi taramada hatalı dosyalar işaretlenir.');
}

// 5 · SunTech intervention
{
  const slide = body('SunTech’te yinelenen kontrolü kaldırdık',
    'Çatı uygunluk fonksiyonu, mevcut güneş enerjisi sistemi varsa başta sıfır döndürüyor.');
  text(slide, 'Başlangıç', X, 2.21, 5.6, 0.39, { fontSize: 24, bold: true });
  text(slide, 'Sadeleştirilmiş sürüm', 6.88, 2.21, 5.57, 0.39, { fontSize: 24, bold: true });
  code(slide, 'ges_norm = 0.0 if mevcut_ges else 1.0\n# Skora katkı\n+ 10.0 * ges_norm', X, 2.83, 5.62, 1.82, 15);
  code(slide, '# Skora katkı\n+ 10.0', 6.88, 2.83, 5.58, 1.82, 16);
  text(slide, 'Hesap devam ediyorsa bu bileşen her zaman 10 puan ekliyor.', X, 5.23, 11.5, 0.78,
    { fontSize: 25, bold: true });
  text(slide, 'Modül  hesap/skor.py', X, 6.46, 11.55, 0.36, { fontSize: 15, color: C.muted });
  slide.addNotes(resultNotes(solar, 'İki kod kesiti, skor ifadesinin ilgili parçasını gösterir. ' +
    'Düzenlemeyi yalnızca deney kopyasına uyguladık. Ağırlıklar, yuvarlama ve eksik trafo mesafesi davranışı aynıdır.'));
}

// 6 · SunTech measured exhibit
{
  const slide = body('SunTech’te puan 6’dan 5’e düştü',
    `Alan katmanında ${solar.scan_before.scanned_files} dosya ve ${solar.scan_before.function_count} fonksiyon ölçüldü.`);
  const screenshot = path.join(evidence, solar.project, 'comparison-filtered.png');
  slide.addImage({ path: screenshot, x: X, y: 2.23, w: 8.52, h: 8.52 * 590 / 1220,
    altText: 'SunTech karşılaştırma raporu. Dallanma 6 ve 5, fiziksel satır aralığı 47 ve 44.' });
  compareValue(slide, 'Fiziksel satır', solar.selected.before.line_span, solar.selected.after.line_span, 9.70, 2.40, 2.85);
  compareValue(slide, 'Modülün en yüksek puanı', solar.module_max_before, solar.module_max_after, 9.70, 3.59, 3.05);
  compareValue(slide, 'Geçen alan testi', solar.test_before.passed, solar.test_after.passed, 9.70, 4.78, 3.0);
  text(slide, 'Çevrimdışı HTML karşılaştırma raporu', X, 6.60, 8.6, 0.3, { fontSize: 14, color: C.muted });
  slide.addNotes(resultNotes(solar, 'Ekran, filtrelenmiş gerçek HTML raporundan alınmıştır. ' +
    'Büyük kutular eşleşen 31 fonksiyonu, filtrelenmiş satır ise sunumda açıklanan tek fonksiyonu gösterir. ' +
    '21 testin tamamı her iki sürümde de geçti.'));
}

// 7 · Second case
{
  const slide = body('Cümle ayırıcıda üç döngü birleşti',
    'Dijital Asistan’da satır sonu, noktalama ve kapanış karakterleri ortak bir yardımcıyla tarandı.');
  text(slide, 'Örnek girdi', X, 2.36, 6.12, 0.43, { fontSize: 22, bold: true });
  text(slide, "Dr. Ahmet 12.05.2025'te geldi. 1. madde okundu. T.C. kimlik no gerekli.", X, 2.92, 6.63, 1.08,
    { fontSize: 21, valign: 'top' });
  line(slide, X, 4.27, 7.05, 4.27);
  text(slide, 'Her iki sürüm bu metni 3 cümleye ayırdı.', X, 4.57, 6.3, 0.84,
    { fontSize: 23, bold: true, valign: 'top' });
  text(slide, 'Yeni yardımcı 3 puan aldı. Modül toplamı 50’den 47’ye düştü.', X, 5.59, 6.45, 0.84,
    { fontSize: 17, color: C.muted, valign: 'top' });
  compareValue(slide, 'Hedef fonksiyonun puanı', textCase.selected.before.branch_score,
    textCase.selected.after.branch_score, 7.76, 2.36, 4.5);
  compareValue(slide, 'Fiziksel satır', textCase.selected.before.line_span,
    textCase.selected.after.line_span, 7.76, 3.60, 4.5);
  compareValue(slide, 'Geçen cümle ayırıcı testi', textCase.test_before.passed,
    textCase.test_after.passed, 7.76, 4.84, 4.5);
  slide.addNotes(resultNotes(textCase, 'Hedef işlev SentenceSplitter._boundaries. Modülün en yüksek puanı 13’ten 11’e düştü. ' +
    'Hedef fonksiyonun puanı 7 iken yeni üst sınır _ends_a_sentence fonksiyonunun 11 puanıdır. ' +
    'Yeni yardımcıyı ayrı göstererek kararların kod içinde nereye taşındığını açıklıyoruz.'));
}

// 8 · Interpretation and sources
{
  const slide = deck.addSlide();
  slide.background = { color: C.ink };
  text(slide, 'İki vakada da hedef puan azaldı', X, 0.76, WIDTH - 1.7, 0.74,
    { fontSize: 36, color: C.cream, bold: true });
  text(slide, `SunTech ${solar.selected.before.branch_score} → ${solar.selected.after.branch_score}` +
    `     Dijital Asistan ${textCase.selected.before.branch_score} → ${textCase.selected.after.branch_score}`,
    X, 1.93, 11.6, 0.74, { fontSize: 30, color: C.light, bold: true });
  text(slide, 'Aynı testler her iki sürümde de geçti. Bulgular, seçilen iki fonksiyonu ve test edilen girdileri kapsıyor.',
    X, 3.02, 10.65, 1.36, { fontSize: 25, color: C.cream, valign: 'top' });
  line(slide, X, 5.10, 12.48, 5.10, C.moss);
  text(slide, 'Yöntem kaynakları', X, 5.35, 10.8, 0.40, { fontSize: 19, bold: true, color: C.dim });
  text(slide, 'Python AST dokümantasyonu', X, 5.90, 5.3, 0.32, {
    fontSize: 16, color: C.cream, hyperlink: { url: 'https://docs.python.org/3.12/library/ast.html', color: C.cream },
  });
  text(slide, 'NIST SP 500-235 · Çevrimsel karmaşıklık', X, 6.36, 10.8, 0.32, {
    fontSize: 16, color: C.cream, hyperlink: {
      url: 'https://www.nist.gov/publications/structured-testing-testing-methodology-using-cyclomatic-complexity-metric',
      color: C.cream,
    },
  });
  slide.addNotes('Fiziksel satır aralığı yorum ve boş satırlardan etkilenir. ' +
    'Dallanma puanı aracın açık sayım kuralına bağlıdır. Deney kanıtları experiments/results.md ve experiments/evidence/results.json dosyalarındadır.');
}

async function writePresentation() {
  const archive = await JSZip.loadAsync(await deck.write({ outputType: 'nodebuffer' }));
  const contentTypes = '[Content_Types].xml';
  const original = await archive.file(contentTypes).async('string');
  // The bundled generator declares one master per slide but writes a single shared master.
  const corrected = original.replace(/<Override PartName="\/(ppt\/slideMasters\/slideMaster\d+\.xml)"[^>]*\/>/g,
    (tag, part) => archive.file(part) ? tag : '');
  archive.file(contentTypes, corrected, { createFolders: false });
  for (const [name, entry] of Object.entries(archive.files)) {
    if (entry.dir) delete archive.files[name];
  }
  fs.writeFileSync(output, await archive.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
}

writePresentation().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
