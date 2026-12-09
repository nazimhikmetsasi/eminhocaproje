
const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');

const root = path.join(__dirname, '..', '..');
const load = createRequire(path.join(root, 'experiments', 'work', 'node', 'index.cjs'));
const PptxGenJS = load('pptxgenjs');
const evidence = path.join(root, 'experiments', 'evidence');
const result = JSON.parse(fs.readFileSync(path.join(evidence, 'faults', 'results.json'), 'utf8'));
const team = JSON.parse(fs.readFileSync(path.join(root, 'teslim', 'ekip.json'), 'utf8'));
const C = { ink: '143234', cream: 'F5F6EE', moss: '287255', muted: '4E6562', border: 'C7D4C7' };
const tr = (v, d = 2) => v.toFixed(d).replace('.', ',');
const pv = (p) => (p < 0.001 ? '< 0,001' : tr(p, 3));
const ds = fs.readFileSync(path.join(evidence, 'faults', 'dataset-summary.csv'), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
const nProj = ds.length, nBugs = ds.reduce((a, r) => a + Number(r[1]), 0);
const nf = (v) => v.toLocaleString('tr-TR');

const deck = new PptxGenJS();
deck.layout = 'LAYOUT_WIDE';
deck.lang = 'tr-TR';
deck.title = 'Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini';

function slide(title, subtitle) {
  const s = deck.addSlide();
  s.background = { color: C.cream };
  s.addText(title, { x: 0.7, y: 0.4, w: 12, h: 0.8, fontFace: 'Arial', fontSize: 30, bold: true, color: C.ink });
  if (subtitle) s.addText(subtitle, { x: 0.7, y: 1.15, w: 12, h: 0.5, fontFace: 'Arial', fontSize: 16, color: C.muted });
  return s;
}

function bullets(title, subtitle, items) {
  slide(title, subtitle).addText(items.map((t) => ({ text: t, options: { bullet: true } })),
    { x: 0.9, y: 1.9, w: 11.5, h: 5, fontFace: 'Arial', fontSize: 20, color: C.ink, valign: 'top', paraSpaceAfter: 10 });
}

function table(title, subtitle, head, rows, note) {
  const cell = (t, bold) => ({ text: String(t), options: { bold, fontFace: 'Arial', fontSize: 16, color: C.ink, align: 'center' } });
  const sl = slide(title, subtitle);
  sl.addTable([head.map((h) => cell(h, true)), ...rows.map((r) => r.map((v) => cell(v, false)))],
    { x: 0.9, y: 1.9, w: 11.5, rowH: 0.42, border: { type: 'solid', color: C.border, pt: 0.8 }, fill: { color: 'FFFEF8' } });
  if (note) sl.addText(note, { x: 0.9, y: 6.2, w: 11.5, h: 0.8, fontFace: 'Arial', fontSize: 16, color: C.muted, valign: 'top' });
}

function image(title, subtitle, file) {
  slide(title, subtitle).addImage({ path: file, x: 1.2, y: 1.9, w: 10.9, h: 4.9, sizing: { type: 'contain', w: 10.9, h: 4.9 } });
}

const as1 = result.as1, as2 = result.as2, as3 = result.as3, cm1 = result.cm1;
const vb = Object.entries(as2.auc.vs_baseline);
const sig = vb.filter(([, t]) => t.median > as2.auc.baseline_median && t.p_holm < 0.05).map(([n]) => n);
const sigText = sig.length === 1 ? `yalnızca ${sig[0]} LOC tabanını sınırda anlamlı biçimde geçti` : sig.length ? `LOC tabanını anlamlı geçenler: ${sig.join(', ')}` : 'hiçbir model LOC tabanını anlamlı geçmedi';

bullets('Python Projelerinde Fonksiyon Düzeyinde Hata Tahmini', 'YZM 4313 Yazılım Mühendisliği Uygulamaları', [...team.members, `Danışman: ${team.advisor}`, team.date]);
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
  const opt = { fontFace: 'Arial', fontSize: 20, color: C.ink, valign: 'top', paraSpaceAfter: 10 };
  s.addText('Sonuç', { x: 0.9, y: 1.5, w: 7, h: 0.4, fontFace: 'Arial', fontSize: 20, bold: true, color: C.moss });
  s.addText(team.conclusions.map((t) => ({ text: t, options: { bullet: true } })), { x: 0.9, y: 2.0, w: 7, h: 4.6, ...opt });
  s.addText('Ekip', { x: 8.4, y: 1.5, w: 4, h: 0.4, fontFace: 'Arial', fontSize: 20, bold: true, color: C.moss });
  s.addText(team.roles.map((t) => ({ text: t, options: { bullet: true } })), { x: 8.4, y: 2.0, w: 4.2, h: 4.6, ...opt });
}

deck.writeFile({ fileName: path.join(root, 'teslim', 'Python-Kod-Kalitesi-Sunum.pptx') });
