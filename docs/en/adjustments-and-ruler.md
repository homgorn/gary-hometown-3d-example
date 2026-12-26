# Key Engineering Adjustments & 52-Photo Light Ruler (English Summary)

Distilled from upstream Chinese docs [`docs/我们做的调整.md`](../我们做的调整.md) and [`review/真照片尺子.md`](../真照片尺子.md).  
**Attribution (CC BY 4.0):** *«江南老家，Gary 曹淦»* — https://github.com/garycaogan/gary-hometown-3d

## 1. Why the Biggest Realism Jump Came from Only Two Numbers
Version 1 of *Old Home* had correct geometry yet looked unmistakably fake. Measuring **52 real photographs** across 8 categories revealed:
- **Real white-wall shadows** are only **0.7–1.8 stops** darker than sunlit areas and slightly **blue/cool** (sky-lit).
- Version 1 shadows were **4 stops darker** and **yellow**.
- Changing just two numbers in [`scene/lib/light.py`](../../scene/lib/light.py) — sun energy `5.2 → 3.7` and indirect sky fill `×2.3` (visible sky untouched) — produced the largest quality leap across all five versions.

## 2. Five Classic Tells That Expose CGI & AI Visuals
1. **Black, yellow shadows** instead of lifted cool sky-lit shadows.
2. **Uniform noise/dirt** instead of gravity-driven leaks (eaves, window sills, rising damp) with clean wall centers.
3. **Showroom spacing** where every prop faces the camera completely unoccluded.
4. **Smooth color without micro-texture** within 0.5m (missing denim weave, wood cracks, nails).
5. **Global oversaturation** (real median HSV saturation outside foliage sits around **15%–23%**).

## 3. Smartphone Optics vs Clean Renders (`post/phone.py`)
Measured against real **iPhone 14 Pro / Pro Max** and **Pixel 8** footage:
- Edge transition (10%–90%): iPhone 14 Pro Max `1.2–1.4 px` (overshoot `6–8%`); Pixel 8 walking `1.7–2.3 px` (overshoot `0–7%`).
- Residual handheld shake (Pixel 8, 1080p RMS): `2.5–5 Hz: 0.25–1.2 px`, `5–9 Hz: 0.13–0.84 px`.
- Real indoor matte black floor: `6–14/255` (never crushed zero); outdoor: `~3/255`.
- Double-pass H.264 encode mimics hardware encoder (`psy=0`, `refs=1`, 1s GOP) + messenger re-compression.

## 4. Upstream Blind-Test Reality Check
When 12 evenly spaced frames were mixed with real phone photos, AI judges caught **all 12** (most obvious: floating-look feet/legs at 16–18s, spider-like rake at 28s, stiff shadow at 37s). Full video blind checks split: smaller Gemini model scored 95% real, larger Gemini model scored 88% 3D. **Audio alone passed as live recording.** Human blind testing was not performed.
