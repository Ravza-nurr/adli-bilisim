import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';
import { AnalysisRecord, getRecordMode } from './historyDb';

let cachedRegularFont: string | null = null;
let cachedBoldFont: string | null = null;

function arrayBufferToBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer);
  const chunkSize = 0x8000;
  let binary = '';
  for (let i = 0; i < bytes.length; i += chunkSize) {
    const sub = bytes.subarray(i, i + chunkSize);
    binary += String.fromCharCode(...sub);
  }
  return btoa(binary);
}

async function loadTurkishFonts(): Promise<{ regular: string; bold: string }> {
  if (cachedRegularFont && cachedBoldFont) {
    return { regular: cachedRegularFont, bold: cachedBoldFont };
  }

  const [regResp, boldResp] = await Promise.all([
    fetch('/fonts/DejaVuSans.ttf'),
    fetch('/fonts/DejaVuSans-Bold.ttf'),
  ]);

  if (!regResp.ok || !boldResp.ok) {
    throw new Error('Türkçe PDF yazı tipi dosyaları (/fonts/DejaVuSans*.ttf) yüklenemedi.');
  }

  const [regBuf, boldBuf] = await Promise.all([
    regResp.arrayBuffer(),
    boldResp.arrayBuffer(),
  ]);

  cachedRegularFont = arrayBufferToBase64(regBuf);
  cachedBoldFont = arrayBufferToBase64(boldBuf);
  return { regular: cachedRegularFont, bold: cachedBoldFont };
}

export function validateRecordForPdf(record: Partial<AnalysisRecord> | null | undefined): asserts record is AnalysisRecord {
  if (!record) {
    throw new Error('Rapor oluşturulacak analiz kaydı bulunamadı veya silinmiş.');
  }
  if (!record.filename || typeof record.filename !== 'string') {
    throw new Error('Analiz kaydında dosya adı eksik.');
  }
  const mode = getRecordMode({
    analysisMode: record.analysisMode,
    prediction: (record.prediction as AnalysisRecord['prediction']) ?? 'RAW',
  });

  if (mode === 'exp5') {
    if (
      record.prediction !== 'RAW' &&
      record.prediction !== 'LSB' &&
      record.prediction !== 'BPCS' &&
      record.prediction !== 'PVD'
    ) {
      throw new Error('EXP5 analiz kaydında geçerli tahmin (RAW/LSB/BPCS/PVD) bulunamadı.');
    }
  } else if (record.prediction !== 'RAW' && record.prediction !== 'STEGO') {
    throw new Error('Analiz kaydında geçerli tahmin (RAW/STEGO) bulunamadı.');
  }

  const baseNumFields: Array<keyof AnalysisRecord> = [
    'confidence',
    'nPatches',
    'imageWidth',
    'imageHeight',
  ];
  const modeNumFields: Array<keyof AnalysisRecord> =
    mode === 'exp5' ? baseNumFields : ['probRaw', 'probStego', ...baseNumFields];

  for (const field of modeNumFields) {
    const val = record[field];
    if (typeof val !== 'number' || !Number.isFinite(val)) {
      throw new Error(`Analiz kaydında eksik veya geçersiz alan: ${String(field)}.`);
    }
  }
  if (!record.modelName) {
    throw new Error('Analiz kaydında model adı eksik.');
  }
}

export function buildSafePdfFilename(originalFilename: string, now: Date = new Date()): string {
  const stem = originalFilename.replace(/\.[^.]+$/, '');
  const asciiSafe = stem
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-zA-Z0-9_-]+/g, '_')
    .replace(/^_+|_+$/g, '')
    .slice(0, 40) || 'gorsel';

  const pad = (n: number) => String(n).padStart(2, '0');
  const stamp = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}_${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
  return `MiaForensics_Rapor_${asciiSafe}_${stamp}.pdf`;
}

function generateReportId(now: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0');
  const d = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}`;
  const rand = Math.random().toString(36).substring(2, 8).toUpperCase();
  return `MF-${d}-${rand}`;
}

function formatDateTr(isoOrDate: string | Date): string {
  const d = typeof isoOrDate === 'string' ? new Date(isoOrDate) : isoOrDate;
  if (Number.isNaN(d.getTime())) return String(isoOrDate);
  return d.toLocaleString('tr-TR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}

function drawMiaForensicsVectorLogo(doc: jsPDF, x: number, y: number, size: number): void {
  const s = size / 32;

  // Koyu logo kutusu
  doc.setFillColor(37, 45, 42); // #252D2A
  doc.setDrawColor(82, 107, 69); // #526B45
  doc.setLineWidth(0.35);
  doc.roundedRect(x, y, size, size, 2.2, 2.2, 'FD');

  // Steganaliz piksel matrisi
  doc.setFillColor(82, 107, 69);
  doc.rect(x + 6 * s, y + 6 * s, 3.5 * s, 3.5 * s, 'F');
  doc.setFillColor(213, 227, 181);
  doc.rect(x + 11 * s, y + 6 * s, 3.5 * s, 3.5 * s, 'F');
  doc.rect(x + 6 * s, y + 11 * s, 3.5 * s, 3.5 * s, 'F');
  doc.setFillColor(166, 198, 74); // #A6C64A
  doc.rect(x + 16 * s, y + 6 * s, 3.5 * s, 3.5 * s, 'F');

  // Büyüteç halkası
  doc.setDrawColor(233, 236, 229); // #E9ECE5
  doc.setLineWidth(0.75);
  doc.circle(x + 14.5 * s, y + 14.5 * s, 8.8 * s, 'S');

  // Büyüteç sapı
  doc.setDrawColor(166, 198, 74);
  doc.setLineWidth(1.0);
  doc.line(x + 21 * s, y + 21 * s, x + 26.5 * s, y + 26.5 * s);

  // Büyüteç içindeki küçük Mia pati izi
  doc.setFillColor(166, 198, 74);
  doc.circle(x + 11.8 * s, y + 12.7 * s, 0.85 * s, 'F');
  doc.circle(x + 13.5 * s, y + 11.5 * s, 0.85 * s, 'F');
  doc.circle(x + 15.5 * s, y + 11.5 * s, 0.85 * s, 'F');
  doc.circle(x + 17.2 * s, y + 12.7 * s, 0.85 * s, 'F');
  doc.ellipse(x + 14.5 * s, y + 15.4 * s, 2.2 * s, 1.7 * s, 'F');
}

export async function generateForensicPdfReport(
  record: AnalysisRecord,
  options: { saveFile?: boolean } = { saveFile: true }
): Promise<{ filename: string; reportId: string; pageCount: number; blob: Blob }> {
  validateRecordForPdf(record);

  const fonts = await loadTurkishFonts();
  const doc = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });

  doc.addFileToVFS('DejaVuSans.ttf', fonts.regular);
  doc.addFont('DejaVuSans.ttf', 'DejaVuSans', 'normal');
  doc.addFileToVFS('DejaVuSans-Bold.ttf', fonts.bold);
  doc.addFont('DejaVuSans-Bold.ttf', 'DejaVuSans', 'bold');
  doc.setFont('DejaVuSans', 'normal');

  const mode = getRecordMode(record);
  const now = new Date();
  const reportId = generateReportId(now);
  const pageWidth = doc.internal.pageSize.getWidth(); // 210
  const pageHeight = doc.internal.pageSize.getHeight(); // 297
  const margin = 15;
  const contentWidth = pageWidth - margin * 2;

  // Kapak / Üst Kimlik Bandı (Graphite & Lime)
  doc.setFillColor(21, 26, 25); // #151A19
  doc.rect(0, 0, pageWidth, 42, 'F');
  doc.setFillColor(166, 198, 74); // #A6C64A
  doc.rect(0, 42, pageWidth, 1.4, 'F');

  drawMiaForensicsVectorLogo(doc, margin, 9, 22);

  doc.setFont('DejaVuSans', 'bold');
  doc.setFontSize(16);
  doc.setTextColor(233, 236, 229); // #E9ECE5
  doc.text('MiaForensics', margin + 27, 17);

  doc.setFont('DejaVuSans', 'normal');
  doc.setFontSize(11);
  doc.setTextColor(213, 227, 181); // #D5E3B5
  doc.text('Görsel Steganaliz Raporu', margin + 27, 24);

  doc.setFontSize(8.5);
  doc.setTextColor(184, 194, 185); // #B8C2B9
  doc.text(`Rapor No: ${reportId}`, pageWidth - margin, 17, { align: 'right' });
  doc.text(`Oluşturulma: ${formatDateTr(now)}`, pageWidth - margin, 23, { align: 'right' });
  doc.text(
    mode === 'exp5'
      ? 'EXP5 (4 Sınıflı Yöntem) Adli Bilişim Değerlendirme Çıktısı'
      : 'EXP3-v4 Adli Bilişim Değerlendirme Çıktısı',
    pageWidth - margin,
    29,
    { align: 'right' }
  );

  let cursorY = 52;

  const ensureSpace = (neededMm: number) => {
    if (cursorY + neededMm > pageHeight - 20) {
      doc.addPage();
      cursorY = 18;
    }
  };

  const addSectionHeading = (title: string) => {
    ensureSpace(14);
    doc.setFont('DejaVuSans', 'bold');
    doc.setFontSize(11);
    doc.setTextColor(37, 45, 42); // #252D2A
    doc.text(title, margin, cursorY);
    doc.setDrawColor(166, 198, 74); // #A6C64A
    doc.setLineWidth(0.5);
    doc.line(margin, cursorY + 1.8, margin + contentWidth, cursorY + 1.8);
    cursorY += 6;
  };

  if (mode === 'exp5') {
    const fmtScorePct = (val: number | undefined) =>
      typeof val === 'number' && Number.isFinite(val) ? `%${(val * 100).toFixed(4)}` : 'Bilgi mevcut değil';
    const fmtScoreRaw = (val: number | undefined) =>
      typeof val === 'number' && Number.isFinite(val) ? val.toFixed(6) : '—';

    // 1. Analiz Bilgileri (EXP5)
    addSectionHeading('1. Analiz Bilgileri');
    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.6,
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
        overflow: 'linebreak',
      },
      headStyles: {
        fillColor: [37, 45, 42],
        textColor: [233, 236, 229],
        fontStyle: 'bold',
      },
      columnStyles: {
        0: { cellWidth: 54, fontStyle: 'bold', fillColor: [242, 245, 243] },
        1: { cellWidth: contentWidth - 54 },
      },
      head: [['Alan', 'Değer']],
      body: [
        ['Analiz Tarihi', formatDateTr(record.createdAt)],
        ['Dosya Adı', record.filename],
        ['Görüntü Boyutları', `${record.imageWidth} × ${record.imageHeight} piksel`],
        ['Model Adı', `Exp5SRMStegNet (${record.modelName})`],
        ['Model Sürümü', 'EXP5'],
        ['SRM', record.srmMode || 'groups3'],
        ['Patch', '64×64 (stride64_edge, yeniden boyutlandırma yok)'],
        ['Pooling', `${record.pooling || 'Norm-LSE'}, tau=${record.lseTau ?? 1.0}`],
        ['Patch Sayısı', `${record.nPatches} adet`],
      ],
    });
    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 8;

    // 2. Analiz Sonucu (EXP5)
    addSectionHeading('2. Analiz Sonucu');
    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.6,
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
      },
      columnStyles: {
        0: { cellWidth: 54, fontStyle: 'bold', fillColor: [242, 245, 243] },
        1: { cellWidth: contentWidth - 54 },
      },
      body: [
        ['Tahmin Edilen Sınıf', record.prediction],
        ['Modelin Softmax Skoru', `%${(record.confidence * 100).toFixed(2)} (argmax(softmax))`],
      ],
    });
    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 4;

    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.5,
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
      },
      headStyles: {
        fillColor: [37, 45, 42],
        textColor: [213, 227, 181],
        fontStyle: 'bold',
      },
      head: [['Sınıf', 'Modelin Softmax Skoru (%)', 'Ham Softmax Değeri']],
      body: [
        ['RAW', fmtScorePct(record.probRaw), fmtScoreRaw(record.probRaw)],
        ['LSB', fmtScorePct(record.probLsb), fmtScoreRaw(record.probLsb)],
        ['BPCS', fmtScorePct(record.probBpcs), fmtScoreRaw(record.probBpcs)],
        ['PVD', fmtScorePct(record.probPvd), fmtScoreRaw(record.probPvd)],
      ],
    });
    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 5;

    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8.2);
    doc.setTextColor(82, 107, 69);
    doc.text(
      'Not: Yukarıdaki skorlar modelin softmax çıktısıdır; kalibre edilmiş istatistiksel olasılık değildir.',
      margin,
      cursorY
    );
    cursorY += 7;

    // 3. Bilimsel Açıklama (EXP5)
    addSectionHeading('3. Bilimsel Açıklama');
    const exp5Explanation =
      record.prediction === 'RAW'
        ? `EXP5 modeli, incelenen "${record.filename}" görselini RAW (temiz) sınıfında değerlendirmiştir (model softmax skoru: %${(record.confidence * 100).toFixed(2)}). Değerlendirme, ${record.nPatches} adet 64×64 yamadan elde edilen 30×3 SRM (groups3) kalıntı yanıtlarının Norm-LSE (tau=1.0) ile birleştirilmesine dayanmaktadır. EXP5 modeli yalnızca steganografi yöntemini sınıflandırmak üzere eğitilmiştir; gizli mesajın içeriğini çözmez, çıkarmaz veya okumaz.`
        : `EXP5 modeli, incelenen "${record.filename}" görselinde ${record.prediction} steganografi yöntemine ait kalıntı izleriyle uyumlu bir desen öngörmüştür (model softmax skoru: %${(record.confidence * 100).toFixed(2)}). Değerlendirme, ${record.nPatches} adet 64×64 yamadan elde edilen 30×3 SRM (groups3) kalıntı yanıtlarının Norm-LSE (tau=1.0) ile birleştirilmesine dayanmaktadır. EXP5 modeli yalnızca steganografi yöntemini (RAW / LSB / BPCS / PVD) sınıflandırır; olası gizli mesajın içeriğini kesinlikle çözmez, çıkarmaz veya okumaz.`;

    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(9.2);
    doc.setTextColor(37, 45, 42);
    const exp5Lines = doc.splitTextToSize(exp5Explanation, contentWidth) as string[];
    ensureSpace(exp5Lines.length * 4.8 + 6);
    doc.text(exp5Lines, margin, cursorY);
    cursorY += exp5Lines.length * 4.8 + 7;

    // 4. Model Performansı (EXP5 val_eval)
    addSectionHeading('4. Model Performansı (val_eval Doğrulama Değerlendirmesi)');
    const exp5PerfNote =
      'Uyarı: Aşağıdaki metrikler yalnızca EXP5 modelinin eğitim dışı bırakılan tarafsız val_eval doğrulama kümesi (1.248 görüntü: 96 RAW, 384 LSB, 384 BPCS, 384 PVD; Checkpoint Epoch 19) üzerindeki sonuçlarıdır. Bağımsız nihai test sonucu değildir ve tekil görsel için başarı garantisi vermez.';
    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8.5);
    doc.setTextColor(82, 107, 69);
    const exp5PerfLines = doc.splitTextToSize(exp5PerfNote, contentWidth) as string[];
    ensureSpace(exp5PerfLines.length * 4.2 + 26);
    doc.text(exp5PerfLines, margin, cursorY);
    cursorY += exp5PerfLines.length * 4.2 + 3;

    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 8.8,
        cellPadding: 2.5,
        halign: 'center',
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
      },
      headStyles: {
        fillColor: [37, 45, 42],
        textColor: [213, 227, 181],
        fontStyle: 'bold',
      },
      head: [['Accuracy', 'Balanced Accuracy', 'Macro F1', 'ROC-AUC (OvR)', 'Örnek Sayısı']],
      body: [['%99.04', '%99.02', '%98.74', '%99.90', '1.248']],
    });
    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 9;

    // 5. Sınırlılıklar (EXP5)
    addSectionHeading('5. Sınırlılıklar');
    const exp5Limitations = [
      '• Bu çıktı istatistiksel bir derin öğrenme modelinin (EXP5 / Exp5SRMStegNet) 4 sınıflı tahminidir.',
      '• Tek başına kesin ve nihai adli bilişim delili niteliğinde değildir; uzman incelemesi ile desteklenmelidir.',
      '• Model yalnızca steganografi yöntemini (RAW, LSB, BPCS, PVD) sınıflandırır; gizli mesajın içeriğini çözmez veya çıkarmaz.',
      '• Sunulan performans metrikleri val_eval doğrulama kümesine aittir; bağımsız nihai test sonucu değildir ve tekil görselde doğruluk garantisi vermez.',
    ];

    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8.8);
    doc.setTextColor(37, 45, 42);
    for (const item of exp5Limitations) {
      const lines = doc.splitTextToSize(item, contentWidth) as string[];
      ensureSpace(lines.length * 4.5 + 2);
      doc.text(lines, margin, cursorY);
      cursorY += lines.length * 4.5 + 1.5;
    }
  } else {
    // 1. Analiz Bilgileri (EXP3-v4 - mevcut yapı korundu)
    addSectionHeading('1. Analiz Bilgileri');

    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.8,
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
        overflow: 'linebreak',
      },
      headStyles: {
        fillColor: [37, 45, 42],
        textColor: [233, 236, 229],
        fontStyle: 'bold',
      },
      columnStyles: {
        0: { cellWidth: 54, fontStyle: 'bold', fillColor: [242, 245, 243] },
        1: { cellWidth: contentWidth - 54 },
      },
      head: [['Alan', 'Değer']],
      body: [
        ['Analiz Tarihi', formatDateTr(record.createdAt)],
        ['Dosya Adı', record.filename],
        ['Görsel Boyutları', `${record.imageWidth} × ${record.imageHeight} piksel`],
        ['Tahmin', record.prediction],
        ['Güven Skoru', `%${(record.confidence * 100).toFixed(2)}`],
        ['RAW Olasılığı', `%${(record.probRaw * 100).toFixed(4)} (${record.probRaw.toFixed(6)})`],
        ['STEGO Olasılığı', `%${(record.probStego * 100).toFixed(4)} (${record.probStego.toFixed(6)})`],
        ['Patch Sayısı', `${record.nPatches} adet (64×64)`],
        ['Model Adı', record.modelName],
      ],
    });

    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 9;

    // 2. Teknik Bilgiler
    addSectionHeading('2. Teknik Bilgiler');

    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.6,
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
      },
      columnStyles: {
        0: { cellWidth: 54, fontStyle: 'bold', fillColor: [242, 245, 243] },
        1: { cellWidth: contentWidth - 54 },
      },
      body: [
        ['Deney / Sürüm', 'EXP3-v4'],
        ['Mimari ve Pooling', 'SRMStegNet (30×3 sabit SRM, groups=3, TLU T=3) + MIL Norm-LSE (tau=1.0)'],
        ['Yama Çıkarımı', '64×64 patch çıkarımı · stride64_edge (yeniden boyutlandırma/interpolasyon yok)'],
        ['Karar Eşiği', '0.5 (prob_stego >= 0.50 ise STEGO, aksi halde RAW)'],
        ['Bag Skoru / Mod', `${record.bagScore.toFixed(6)} · Orijinal Mod: ${record.imageModeOriginal || 'RGB'} (${record.imageFormat || 'PNG'})`],
      ],
    });

    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 9;

    // 3. Sonuç Açıklaması
    addSectionHeading('3. Sonuç Açıklaması');
    const explanation =
      record.prediction === 'RAW'
        ? `Model, incelenen "${record.filename}" görselini RAW (steganografi izi tespit edilmeyen) sınıfında değerlendirmiştir. Hesaplanan RAW olasılığı %${(record.probRaw * 100).toFixed(2)}, STEGO olasılığı ise %${(record.probStego * 100).toFixed(2)} düzeyindedir. Bu değerlendirme, görselden çıkarılan ${record.nPatches} adet 64×64 yamanın SRM yüksek geçirgen kalıntı yanıtlarının Norm-LSE birleştirmesi sonucunda 0.50 karar eşiğinin altında kalmasına dayanmaktadır.`
        : `Model, incelenen "${record.filename}" görselini STEGO (steganografik değişiklik izi taşıma olasılığı yüksek) sınıfında değerlendirmiştir. Hesaplanan STEGO olasılığı %${(record.probStego * 100).toFixed(2)}, RAW olasılığı ise %${(record.probRaw * 100).toFixed(2)} düzeyindedir. Bu değerlendirme, görselden çıkarılan ${record.nPatches} adet 64×64 yamanın SRM yüksek geçirgen kalıntı yanıtlarının Norm-LSE birleştirmesi sonucunda 0.50 karar eşiğine ulaşmasına dayanmaktadır; model gizli bir mesajı çıkarmamakta, içeriğini okumamakta ve kullanılan steganografi yöntemini adlandırmamaktadır.`;

    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(9.2);
    doc.setTextColor(37, 45, 42);
    const expLines = doc.splitTextToSize(explanation, contentWidth) as string[];
    ensureSpace(expLines.length * 4.8 + 6);
    doc.text(expLines, margin, cursorY);
    cursorY += expLines.length * 4.8 + 7;

    // 4. Model Performansı (Ayrı Bölüm - Final Test Değerlendirmesi)
    addSectionHeading('4. Model Performansı (Nihai Test Değerlendirmesi)');
    const perfNote =
      'Not: Aşağıdaki metrikler incelenen tekil görselin sonucu değildir; EXP3-v4 modelinin eğitim ve doğrulamadan tamamen izole edilmiş 1.872 görüntülük (144 RAW + 1.728 STEGO) nihai test kümesi üzerindeki ayrı değerlendirme sonuçlarıdır.';
    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8.5);
    doc.setTextColor(82, 107, 69);
    const perfLines = doc.splitTextToSize(perfNote, contentWidth) as string[];
    ensureSpace(perfLines.length * 4.2 + 26);
    doc.text(perfLines, margin, cursorY);
    cursorY += perfLines.length * 4.2 + 3;

    autoTable(doc, {
      startY: cursorY,
      margin: { left: margin, right: margin },
      theme: 'grid',
      styles: {
        font: 'DejaVuSans',
        fontSize: 9,
        cellPadding: 2.6,
        halign: 'center',
        textColor: [21, 26, 25],
        lineColor: [200, 208, 204],
        lineWidth: 0.2,
      },
      headStyles: {
        fillColor: [37, 45, 42],
        textColor: [213, 227, 181],
        fontStyle: 'bold',
      },
      head: [['Accuracy', 'ROC-AUC', 'Balanced Accuracy', 'Macro F1']],
      body: [['%99.41', '%99.947', '%99.36', '%97.99']],
    });

    cursorY = ((doc as unknown as { lastAutoTable?: { finalY: number } }).lastAutoTable?.finalY ?? cursorY) + 9;

    // 5. Sınırlılıklar
    addSectionHeading('5. Sınırlılıklar');
    const limitations = [
      '• Bu çıktı istatistiksel bir derin öğrenme modelinin (EXP3-v4) tahminidir.',
      '• Tek başına kesin ve nihai adli bilişim delili niteliğinde değildir; uzman incelemesi ve ek doğrulama araçlarıyla desteklenmelidir.',
      '• Model yalnızca ikili RAW / STEGO sınıflandırması yapar.',
      '• Olası gizli mesajın içeriğini okumaz, çıkarmaz ve kullanılan gömme yöntemini (LSB, PVD, BPCS vb.) belirlemez.',
    ];

    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8.8);
    doc.setTextColor(37, 45, 42);
    for (const item of limitations) {
      const lines = doc.splitTextToSize(item, contentWidth) as string[];
      ensureSpace(lines.length * 4.5 + 2);
      doc.text(lines, margin, cursorY);
      cursorY += lines.length * 4.5 + 1.5;
    }
  }

  // Sayfa altbilgisi (tüm sayfalara sayfa numarası)
  const totalPages = doc.getNumberOfPages();
  for (let p = 1; p <= totalPages; p++) {
    doc.setPage(p);
    doc.setDrawColor(210, 216, 212);
    doc.setLineWidth(0.2);
    doc.line(margin, pageHeight - 13, pageWidth - margin, pageHeight - 13);
    doc.setFont('DejaVuSans', 'normal');
    doc.setFontSize(8);
    doc.setTextColor(110, 120, 115);
    doc.text(`MiaForensics · ${reportId}`, margin, pageHeight - 8.5);
    doc.text(`Sayfa ${p} / ${totalPages}`, pageWidth - margin, pageHeight - 8.5, { align: 'right' });
  }

  const outFilename = buildSafePdfFilename(record.filename, now);
  const blob = doc.output('blob');
  if (options.saveFile !== false) {
    doc.save(outFilename);
  }

  return { filename: outFilename, reportId, pageCount: totalPages, blob };
}
