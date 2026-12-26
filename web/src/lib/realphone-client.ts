import type { ClientPresetParams } from '../data/presets';

export interface BrowserAuditMetrics {
  over: number;
  d20: number;
  d40: number;
  p5: number;
  p50: number;
  p95: number;
  S50: number;
  S90: number;
  b: number;
  hf50: number;
  flat: number;
  edge: number;
}

export interface BrowserAuditIssue {
  metric: string;
  severity: 'high' | 'medium' | 'low';
  actual: number;
  ref: string;
  msgEn: string;
  msgRu: string;
}

export interface BrowserAuditResult {
  score: number;
  recommendedPreset: string;
  sceneLabelEn: string;
  sceneLabelRu: string;
  metrics: BrowserAuditMetrics;
  issues: BrowserAuditIssue[];
}

function rgbToLabB(r: number, g: number, b: number): number {
  const lin = (v: number) => {
    const x = v / 255;
    return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
  };
  const R = lin(r), G = lin(g), B = lin(b);
  const Y = (0.2126729 * R + 0.7151522 * G + 0.0721750 * B);
  const Z = (0.0193339 * R + 0.1191920 * G + 0.9503041 * B) / 1.08883;
  const f = (t: number) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  return 200 * (f(Y) - f(Z));
}

function seededRand(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

export function auditImageData(img: ImageData): BrowserAuditResult {
  const { width: w, height: h, data } = img;
  const n = w * h;
  const luma = new Float32Array(n);
  const satMid: number[] = [];
  let overCount = 0;
  let d20Count = 0;
  let d40Count = 0;
  let bSum = 0;
  let bCount = 0;

  for (let i = 0; i < n; i++) {
    const idx = i * 4;
    const r = data[idx], g = data[idx + 1], b = data[idx + 2];
    const y = 0.299 * r + 0.587 * g + 0.114 * b;
    luma[i] = y;
    const mx = Math.max(r, g, b);
    const mn = Math.min(r, g, b);
    if (mx >= 250) overCount++;
    if (y < 20) d20Count++;
    if (y < 40) d40Count++;
    if (y > 25 && y < 245) {
      if (i % 4 === 0) {
        satMid.push(mx > 0 ? ((mx - mn) / mx) * 100 : 0);
        bSum += rgbToLabB(r, g, b);
        bCount++;
      }
    }
  }

  const lumaSample: number[] = [];
  const step = Math.max(1, Math.floor(n / 12000));
  for (let i = 0; i < n; i += step) lumaSample.push(luma[i]);
  lumaSample.sort((a, b) => a - b);
  const pct = (arr: number[], q: number) =>
    arr.length ? arr[Math.min(arr.length - 1, Math.floor((q / 100) * arr.length))] : 0;

  satMid.sort((a, b) => a - b);

  // Laplacian sharpness blocks (48x48) & simple Sobel edge density
  const blk = 32;
  const lapStds: number[] = [];
  let edgeHits = 0;
  let edgeTotal = 0;

  for (let by = 1; by < h - blk; by += blk) {
    for (let bx = 1; bx < w - blk; bx += blk) {
      let sum = 0;
      let sum2 = 0;
      let cnt = 0;
      for (let y = by; y < by + blk; y += 2) {
        for (let x = bx; x < bx + blk; x += 2) {
          const c = y * w + x;
          const lap = luma[c - 1] + luma[c + 1] + luma[c - w] + luma[c + w] - 4 * luma[c];
          sum += lap;
          sum2 += lap * lap;
          cnt++;
          const gx = Math.abs(luma[c + 1] - luma[c - 1]);
          const gy = Math.abs(luma[c + w] - luma[c - w]);
          if (gx + gy > 28) edgeHits++;
          edgeTotal++;
        }
      }
      const mean = sum / Math.max(cnt, 1);
      lapStds.push(Math.sqrt(Math.max(0, sum2 / Math.max(cnt, 1) - mean * mean)));
    }
  }
  lapStds.sort((a, b) => a - b);
  const flatCount = lapStds.filter((v) => v < 3.0).length;

  const metrics: BrowserAuditMetrics = {
    over: Number(((overCount / Math.max(n, 1)) * 100).toFixed(1)),
    d20: Number(((d20Count / Math.max(n, 1)) * 100).toFixed(1)),
    d40: Number(((d40Count / Math.max(n, 1)) * 100).toFixed(1)),
    p5: Math.round(pct(lumaSample, 5)),
    p50: Math.round(pct(lumaSample, 50)),
    p95: Math.round(pct(lumaSample, 95)),
    S50: Number(pct(satMid, 50).toFixed(1)),
    S90: Number(pct(satMid, 90).toFixed(1)),
    b: Number((bSum / Math.max(bCount, 1)).toFixed(1)),
    hf50: Number(pct(lapStds, 50).toFixed(1)),
    flat: Number(((flatCount / Math.max(lapStds.length, 1)) * 100).toFixed(0)),
    edge: Number(((edgeHits / Math.max(edgeTotal, 1)) * 100).toFixed(1)),
  };

  const isDoor = metrics.d40 >= 50 && metrics.p50 < 45;
  const isIndoor = !isDoor && metrics.p50 < 98;
  const sceneLabelEn = isDoor
    ? 'Dark interior facing bright doorway'
    : isIndoor
      ? 'Indoor room / low light'
      : 'Outdoor daylight / facade';
  const sceneLabelRu = isDoor
    ? 'Тёмный интерьер против светлого проёма'
    : isIndoor
      ? 'Интерьер / помещение'
      : 'Улица / дневной свет';

  const issues: BrowserAuditIssue[] = [];
  let penalty = 0;
  let recommendedPreset = 'subtle_raw';

  if (metrics.S50 > 28) {
    penalty += Math.min(26, (metrics.S50 - 28) * 1.1);
    recommendedPreset = 'pixel8_walk';
    issues.push({
      metric: 'S50',
      severity: metrics.S50 > 45 ? 'high' : 'medium',
      actual: metrics.S50,
      ref: '8–26%',
      msgEn: 'Mid-tone saturation exceeds typical smartphone photos (common AI/CGI cue).',
      msgRu: 'Насыщенность выше типичных фото со смартфона — частый признак AI/CGI.',
    });
  }
  const refD40Max = isDoor ? 82 : isIndoor ? 46 : 22;
  const refD40Min = isDoor ? 32 : isIndoor ? 12 : 3;
  if (metrics.d40 < refD40Min || metrics.d40 > refD40Max) {
    penalty += 14;
    if (isIndoor || metrics.d40 < 6) recommendedPreset = 'night_corridor';
    issues.push({
      metric: 'd40',
      severity: 'medium',
      actual: metrics.d40,
      ref: `${refD40Min}–${refD40Max}%`,
      msgEn: 'Near-black shadow share falls outside natural camera exposure range.',
      msgRu: 'Доля глубоких теней (<40) выходит за рамки естественной экспозиции.',
    });
  }
  if (metrics.p5 <= 2 && isIndoor) {
    penalty += 10;
    recommendedPreset = 'night_corridor';
    issues.push({
      metric: 'p5',
      severity: 'medium',
      actual: metrics.p5,
      ref: '4–24',
      msgEn: 'Shadows crush to pure zero; real phone sensors keep a matte floor around 4–12.',
      msgRu: 'Тени провалены в чистый ноль; реальный сенсор оставляет матовый пол 4–12.',
    });
  }
  if (metrics.flat > 65 && metrics.hf50 < 4) {
    penalty += 22;
    recommendedPreset = 'messenger_2x';
    issues.push({
      metric: 'flat',
      severity: 'high',
      actual: metrics.flat,
      ref: '0–40%',
      msgEn: 'Large surfaces look completely noiseless and smooth (classic synthetic render tell).',
      msgRu: 'Большие области идеально гладкие и без шума — явный признак синтетики.',
    });
  }
  if (metrics.b > 13 || metrics.b < -10) {
    penalty += 10;
    if (recommendedPreset === 'subtle_raw') recommendedPreset = 'pixel8_walk';
    issues.push({
      metric: 'b*',
      severity: 'low',
      actual: metrics.b,
      ref: '-5..+11',
      msgEn: 'Yellow/blue cast drifts outside typical real-phone white balance.',
      msgRu: 'Жёлто-синий сдвиг (Lab b*) уходит за типовой баланс смартфона.',
    });
  }
  if (metrics.over > 15) {
    penalty += 8;
    issues.push({
      metric: 'over',
      severity: 'low',
      actual: metrics.over,
      ref: '0–11%',
      msgEn: 'High clipped-white area compared to HDR phone tone mapping.',
      msgRu: 'Высокая доля выбитого белого по сравнению с HDR-телефоном.',
    });
  }

  return {
    score: Math.max(0, Math.min(100, Math.round(100 - penalty))),
    recommendedPreset,
    sceneLabelEn,
    sceneLabelRu,
    metrics,
    issues: issues.slice(0, 4),
  };
}

export function renderPhonePresetToCanvas(
  srcCanvas: HTMLCanvasElement,
  dstCanvas: HTMLCanvasElement,
  preset: ClientPresetParams,
  strength: number,
  seed: number = 42,
): void {
  const w = srcCanvas.width;
  const h = srcCanvas.height;
  dstCanvas.width = w;
  dstCanvas.height = h;
  const sCtx = srcCanvas.getContext('2d', { willReadFrequently: true });
  const dCtx = dstCanvas.getContext('2d', { willReadFrequently: true });
  if (!sCtx || !dCtx) return;

  const srcData = sCtx.getImageData(0, 0, w, h);
  if (strength <= 0.001) {
    dCtx.putImageData(srcData, 0, 0);
    return;
  }

  // Optional subtle softness pre-pass using native canvas blur
  const tmp = document.createElement('canvas');
  tmp.width = w;
  tmp.height = h;
  const tCtx = tmp.getContext('2d', { willReadFrequently: true });
  if (!tCtx) return;
  const blur = preset.blurPx * strength;
  if (blur > 0.05) {
    tCtx.filter = `blur(${blur.toFixed(2)}px)`;
  }
  tCtx.drawImage(srcCanvas, 0, 0);
  tCtx.filter = 'none';
  const softData = tCtx.getImageData(0, 0, w, h);

  const sd = srcData.data;
  const bd = softData.data;
  const out = dCtx.createImageData(w, h);
  const od = out.data;

  const rng = seededRand(seed);
  const cx = w * 0.5;
  const cy = h * 0.5;
  const maxR2 = cx * cx + cy * cy || 1;
  const caShift = Math.round(preset.caPx * strength);
  const vigK = preset.vignette * strength;
  const noiseAmt = preset.noise * strength;
  const sharpAmt = preset.sharpen * strength;
  const floorLift = preset.floorLift * strength;
  const sat = 1 + (preset.sat - 1) * strength;
  const warmth = preset.warmth * strength;

  for (let y = 0; y < h; y++) {
    const dy = y - cy;
    for (let x = 0; x < w; x++) {
      const dx = x - cx;
      const r2 = (dx * dx + dy * dy) / maxR2;
      const vig = Math.max(0.42, 1 - vigK * Math.pow(r2, 1.15));
      const idx = (y * w + x) * 4;

      // Subtle lateral CA on outer region
      let r = bd[idx];
      let g = bd[idx + 1];
      let b = bd[idx + 2];
      if (caShift > 0 && r2 > 0.18) {
        const rx = Math.max(0, Math.min(w - 1, x + (dx > 0 ? caShift : -caShift)));
        const bx = Math.max(0, Math.min(w - 1, x - (dx > 0 ? caShift : -caShift)));
        r = bd[(y * w + rx) * 4];
        b = bd[(y * w + bx) * 4 + 2];
      }

      // Unsharp halo approximation (original - soft)
      const hr = (sd[idx] - bd[idx]) * sharpAmt;
      const hg = (sd[idx + 1] - bd[idx + 1]) * sharpAmt;
      const hb = (sd[idx + 2] - bd[idx + 2]) * sharpAmt;

      r = (r + hr) * vig + warmth;
      g = (g + hg) * vig;
      b = (b + hb) * vig - warmth * 0.8;

      // Saturation adjustment around luminance
      const lum = 0.299 * r + 0.587 * g + 0.114 * b;
      r = lum + (r - lum) * sat;
      g = lum + (g - lum) * sat;
      b = lum + (b - lum) * sat;

      // Matte black floor lift + ISO-scaled shot noise (stronger in shadows & corners)
      const shadowWeight = 1.25 - Math.min(1, lum / 220);
      const cornerGain = 1 + 0.4 * r2;
      const nVal = (rng() + rng() - 1) * noiseAmt * shadowWeight * cornerGain;
      const floor = floorLift * (1 - Math.min(1, lum / 180));

      const fr = Math.max(0, Math.min(255, r + floor + nVal));
      const fg = Math.max(0, Math.min(255, g + floor + nVal * 0.92));
      const fb = Math.max(0, Math.min(255, b + floor + nVal * 1.08));

      // Blend with original according to strength
      od[idx] = Math.round(sd[idx] * (1 - strength) + fr * strength);
      od[idx + 1] = Math.round(sd[idx + 1] * (1 - strength) + fg * strength);
      od[idx + 2] = Math.round(sd[idx + 2] * (1 - strength) + fb * strength);
      od[idx + 3] = 255;
    }
  }
  dCtx.putImageData(out, 0, 0);
}
