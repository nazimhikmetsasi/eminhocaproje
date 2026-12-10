
const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');

const root = path.join(__dirname, '..', '..');
const load = createRequire(path.join(root, 'experiments', 'work', 'node', 'index.cjs'));
const PptxGenJS = load('pptxgenjs');
const evidence = path.join(root, 'experiments', 'evidence');
const result = JSON.parse(fs.readFileSync(path.join(evidence, 'faults', 'results.json'), 'utf8'));
const team = JSON.parse(fs.readFileSync(path.join(root, 'teslim', 'ekip.json'), 'utf8'));
const C = { ink: '12263A', paper: 'F2F6FA', teal: '137C73', muted: '425A71',
  border: 'D7E3ED', white: 'FFFFFF', light: 'A9E8DA', navy: '10283E' };
const tr = (v, d = 2) => v.toFixed(d).replace('.', ',');
const pv = (p) => (p < 0.001 ? '< 0,001' : tr(p, 3));
const ds = fs.readFileSync(path.join(evidence, 'faults', 'dataset-summary.csv'), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
const nProj = ds.length, nBugs = ds.reduce((a, r) => a + Number(r[1]), 0);
const nf = (v) => v.toLocaleString('tr-TR');

const deck = new PptxGenJS();
deck.layout = 'LAYOUT_WIDE';
deck.lang = 'tr-TR';
deck.title = 'Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini';
deck.theme = { headFontFace: 'Aptos Display', bodyFontFace: 'Aptos', lang: 'tr-TR' };
const rect = deck.ShapeType.rect;
let number = 0;

function box(s, x, y, w, h, color) {
  s.addShape(rect, { x, y, w, h, line: { transparency: 100 }, fill: { color } });
}

function txt(s, text, x, y, w, h, opts = {}) {
  s.addText(text, { x, y, w, h, margin: 0, fontFace: 'Aptos', fontSize: 20,
    color: C.ink, valign: 'mid', ...opts });
}

function slide(title, subtitle) {
  const s = deck.addSlide();
  number++;
  s.background = { color: C.paper };
  box(s, 0, 0, 13.333, 0.1, C.teal);
  txt(s, title, 0.72, 0.43, 11.9, 0.64, { bold: true, fontSize: 34, fontFace: 'Aptos Display' });
  if (subtitle) txt(s, subtitle, 0.74, 1.19, 11.85, 0.48, { fontSize: 17, color: C.muted });
  box(s, 0.72, 7.02, 11.9, 0.015, C.border);
  txt(s, 'YZM 4313  /  Python kod kalitesi', 0.74, 7.13, 9, 0.2, { fontSize: 10, color: C.muted });
  txt(s, String(number).padStart(2, '0'), 11.9, 7.13, 0.7, 0.2, { fontSize: 10, align: 'right', color: C.muted });
  return s;
}

function bullets(title, subtitle, items) {
  const s = slide(title, subtitle);
  const h = Math.min(1.27, (4.95 - 0.14 * (items.length - 1)) / items.length);
  items.forEach((item, i) => {
    const y = 1.84 + i * (h + 0.14);
    box(s, 0.74, y, 11.85, h, C.white);
    box(s, 0.74, y, 0.055, h, C.teal);
    txt(s, item, 1.02, y + 0.08, 11.23, h - 0.16, { fontSize: 20 });
  });
}

function table(title, subtitle, head, rows, note) {
  const sl = slide(title, subtitle);
  const height = rows.length > 6 ? 0.416 : 0.55;
  const cell = (t, i, j) => ({ text: String(t), options: {
    bold: i === 0 || j === 0, align: j === 0 ? 'left' : 'center',
    color: i === 0 ? C.white : C.ink,
    fill: { color: i === 0 ? C.navy : i % 2 ? C.white : 'E6EEF5' },
  } });
  sl.addTable([head, ...rows].map((row, i) => row.map((t, j) => cell(t, i, j))), {
    x: 0.74, y: 1.86, w: 11.85, rowH: height, margin: [2, 10, 2, 10],
    fontFace: 'Aptos', fontSize: 15.5, border: { type: 'none' }, autoPage: false,
  });
  if (note) txt(sl, note, 0.78, 1.98 + (rows.length + 1) * height, 11.7, 1.02,
    { fontSize: 15, color: C.muted, valign: 'top' });
}

function image(title, subtitle, file) {
  const s = slide(title, subtitle);
  box(s, 0.74, 1.8, 11.85, 5.08, C.white);
  const png = fs.readFileSync(file);
  const aspect = png.readUInt32BE(16) / png.readUInt32BE(20);
  const h = Math.min(4.8, 11.49 / aspect);
  const w = h * aspect;
  s.addImage({ path: file, x: (13.333 - w) / 2, y: 1.94 + (4.8 - h) / 2, w, h });
}

const as1 = result.as1, as2 = result.as2, as3 = result.as3, cm1 = result.cm1;
const vb = Object.entries(as2.auc.vs_baseline);
const sig = vb.filter(([, t]) => t.median > as2.auc.baseline_median && t.p_holm < 0.05).map(([n]) => n);
const sigText = sig.length === 1 ? `yalnızca ${sig[0]} LOC tabanını sınırda anlamlı biçimde geçti` : sig.length ? `LOC tabanını anlamlı geçenler: ${sig.join(', ')}` : 'hiçbir model LOC tabanını anlamlı geçmedi';

{
  const s = deck.addSlide();
  number++;
  s.background = { color: C.navy };
  box(s, 0.76, 1.42, 0.08, 2.26, C.light);
  txt(s, 'YZM 4313  /  Yazılım Mühendisliği Uygulamaları', 1.02, 0.68, 11.2, 0.35,
    { color: C.light, fontSize: 17, bold: true });
  txt(s, 'Python Projelerinde\nFonksiyon Düzeyinde\nHata Tahmini', 1.02, 1.4, 11.25, 2.32,
    { color: C.white, fontFace: 'Aptos Display', fontSize: 46, bold: true });
  const figures = [[nf(nProj), 'Python projesi'], [nf(nBugs), 'hata kaydı'],
    [nf(as2.functions), 'fonksiyon sürümü']];
  figures.forEach(([value, label], i) => {
    const x = 1.02 + 3.87 * i;
    box(s, x, 4.13, 3.57, 1.19, '1C3B55');
    txt(s, value, x + 0.19, 4.27, 3.13, 0.48, { color: C.light, fontSize: 30, bold: true });
    txt(s, label, x + 0.2, 4.83, 3.12, 0.28, { color: C.white, fontSize: 15 });
  });
  txt(s, team.members.join('  ·  '), 1.02, 5.72, 11.13, 0.56, { color: C.white, fontSize: 16 });
  txt(s, `Danışman  ${team.advisor}   /   ${team.date}`, 1.02, 6.45, 11.13, 0.42,
    { color: 'CCDCE9', fontSize: 15 });
}
bullets('Problem', 'Test bütçesi sınırlıyken hangi fonksiyonlara bakmalı?', ['Her fonksiyonu eşit test etmek pahalı', 'Statik metrikler riskli fonksiyonları önceden işaretleyebilir mi?', 'NASA verisiyle çok çalışıldı; Python fonksiyonları için az kanıt var']);
bullets('Araştırma soruları', null, ['AS1 · Aracın dallanma puanı radon CC ile ne kadar uyumlu?', 'AS2 · 21 statik metrikle hangi sınıflandırıcı hatalı fonksiyonu en iyi ayırır? Yalnızca LOC tabanını geçer mi?', 'AS3 · Çoğunluk oylamasıyla seçilen metrikler performansı korur mu?']);
bullets('Literatür bağlamı', null, ['McCabe (1976) çevrimsel karmaşıklık, Halstead (1977) yazılım bilimi', 'NASA MDP verileri ve veri kalitesi eleştirileri', 'Topluluk sınıflandırıcılar (Yücalar ve ark., 2020)', 'Çoğunluk oylamalı öznitelik seçimi (Borandağ ve ark., 2019)']);
image('Araç: AST\'den rapora', 'Refaktör deneyi: SunTech uygunluk_skoru_hesapla 6 → 5, 21 test iki sürümde de geçti', path.join(evidence, 'suntech-cati-radari', 'comparison-filtered.png'));
bullets('Veri: BugsInPy', `${nf(as2.functions)} benzersiz fonksiyon sürümü, ${nf(as2.faulty)} hatalı`, [`${nProj} gerçek Python projesi, ${nBugs} hata, düzeltme commit'leri`, `Tekilleştirme: ${nf(result.meta.rows_before_dedup)} kullanılabilir satır → ${nf(result.meta.unique_versions)} benzersiz sürüm`, 'Yamanın değiştirdiği satır → onu içeren en içteki fonksiyon hatalı', 'Temiz sınıf: düzeltilen dosyalardaki diğer fonksiyonlar', 'Proje kodu çalıştırılmadı, yalnızca git ile okundu']);
bullets('Öznitelikler', '21 metrik, log(1 + x) dönüşümü', ['Araç: dallanma puanı, fiziksel satır aralığı', 'radon: CC, LOC/LLOC/SLOC, yorum, boş satır', 'Halstead: h1, h2, N1, N2, hacim, zorluk, efor, zaman, tahmini hata', 'Bakım yapılabilirlik indeksi']);
bullets('AS1 · Ölçüm uyumu', `Spearman ρ = ${tr(as1.spearman_rho, 3)} (n = ${nf(as1.n)})`, [`Puanların %${tr(100 * as1.exact_match_share)} kadarı birebir aynı`, `Farklı ${nf(as1.nonzero_differences)} fonksiyonun ${nf(as1.nonzero_explained)} tanesi (%${tr(100 * as1.nonzero_explained / as1.nonzero_differences)}) with, assert ve else dallarından`, `${nf(as1.nonzero_differences - as1.nonzero_explained)} fark bu yapılarla açıklanamadı`]);
bullets('Yöntem', null, ['9 sınıflandırıcı: LR, NB, DT, kNN, RF, Voting, Bagging, AdaBoost, GBM', 'Tabanlar: rastgele ve yalnızca LOC kullanan LR', 'Dosya gruplu 10 katlı çapraz doğrulama', 'AUC, F1, MCC · Friedman ve Holm düzeltmeli Wilcoxon, Cliff\'s δ']);
image('AS2 · AUC dağılımı', `LOC tabanı medyan AUC ${tr(as2.auc.baseline_median)}; ${sigText}`, path.join(evidence, 'faults', 'auc.png'));
const dir = (t) => (t.p_holm < 0.05 ? (t.median > as2.auc.baseline_median ? '↑' : '↓') : '=');
const nUp = vb.filter(([, t]) => dir(t) === '↑').length, nDown = vb.filter(([, t]) => dir(t) === '↓').length;
table('AS2 · LOC tabanına karşı', `${nUp} model anlamlı biçimde üstün, ${nDown} model anlamlı biçimde daha kötü (Friedman p ${pv(as2.auc.friedman.p)})`, ['Model', 'AUC', 'MCC', 'Holm p', "Cliff's δ", 'Yön'],
  vb.map(([n, t]) => [n, tr(t.median), tr(as2.summary[n].mcc), pv(t.p_holm), tr(t.cliffs_delta), dir(t)]), 'AUC, yalnızca LOC tabanına karşı, Holm düzeltmeli: ↑ anlamlı üstün · ↓ anlamlı kötü · = fark anlamlı değil');
const d3 = (n) => as3.summary[n].auc - as2.summary[n].auc;
const mods3 = ['LR', 'kNN', 'RF', 'Voting', 'GBM'];
const drops = mods3.filter((n) => d3(n) < -0.01).map((n) => `${n} ${tr(d3(n), 3)}`);
table('AS3 ve NASA CM1', `Seçilen metrikler: ${as3.selected_on_all_data.join(', ')}`, ['Model', 'AUC tüm', 'AUC seçimli', 'AUC CM1'],
  mods3.map((n) => [n, tr(as2.summary[n].auc), tr(as3.summary[n].auc), tr(cm1.summary[n].auc)]),
  `LR için AUC değişmedi (${tr(d3('LR'), 3)}); seçimle düşenler: ${drops.join(', ')}
Seçilen metrikle LR artık LOC tabanını anlamlı geçmiyor (Holm p = ${tr(as3.auc.vs_baseline.LR.p_holm, 3)})
CM1 farklı veri ve doğrulama düzeni; doğrudan kıyaslanamaz`);
bullets('Ek bulgu ve sınırlılıklar', null, ['Pil simülasyonu: mevcut testlerin kaçırdığı 3 değişikliği genişletilmiş testler (bu vaka için tasarlandı) yakaladı', 'Etiket gürültüsü: düzeltme commit\'i ilgisiz değişiklik içerebilir', 'Temiz sınıf yalnızca düzeltilen dosyalardan; metrikler boyutla ilişkili', '17 projeden ekosistem geneline çıkarım yapılamaz']);
{
  const s = slide('Sonuç ve ekip', null);
  box(s, 0.74, 1.5, 7.25, 5.22, C.white);
  box(s, 8.18, 1.5, 4.41, 5.22, C.navy);
  txt(s, 'Sonuç', 1.02, 1.76, 6.68, 0.42, { bold: true, color: C.teal, fontSize: 23 });
  txt(s, 'Ekip', 8.46, 1.76, 3.84, 0.42, { bold: true, color: C.light, fontSize: 23 });
  team.conclusions.forEach((item, i) => {
    const y = 2.41 + i * 1.28;
    if (i) box(s, 1.02, y - 0.08, 6.65, 0.013, C.border);
    txt(s, item, 1.02, y, 6.65, 1.05, { fontSize: 19 });
  });
  team.roles.forEach((item, i) => {
    txt(s, item, 8.46, 2.4 + i * 0.92, 3.83, 0.72, { color: C.white, fontSize: 16 });
  });
}

deck.writeFile({ fileName: path.join(root, 'teslim', 'Python-Kod-Kalitesi-Sunum.pptx') });
