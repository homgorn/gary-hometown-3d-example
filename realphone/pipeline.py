"""Core smartphone optical/sensor/NR/LTM/tone/sharpen pipeline for SDR & EXR.

Ported and generalized from MIT-licensed `post/phone.py`:
Copyright (c) 2026 Gary (曹淦) — https://github.com/garycaogan/gary-hometown-3d
SDR ingest, preset system & strength blending Copyright (c) 2026 RealPhone Lab.
Licensed under the MIT License.
"""
from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .io_utils import (
    apply_watermark,
    clamp_and_make_even,
    load_sdr_rgb,
    make_compare_sheet,
    read_exr_lazy,
    save_sdr_rgb,
)
from .presets import get_preset

F4 = np.float32
LUM = np.array([[0.2126, 0.7152, 0.0722]], F4)
SW = np.array([[0.25, 0.6, 0.15]], F4)


def srgb_to_linear(rgb_01: np.ndarray) -> np.ndarray:
    """IEC 61966-2-1 inverse sRGB transfer function."""
    x = np.clip(np.asarray(rgb_01, dtype=F4), 0.0, 1.0)
    return np.where(x <= F4(0.04045), x / F4(12.92), np.power((x + F4(0.055)) / F4(1.055), F4(2.4))).astype(F4)


def linear_to_srgb(lin: np.ndarray) -> np.ndarray:
    """IEC 61966-2-1 forward sRGB transfer function."""
    x = np.maximum(np.asarray(lin, dtype=F4), F4(0.0))
    return np.where(
        x <= F4(0.0031308),
        x * F4(12.92),
        F4(1.055) * np.power(np.maximum(x, F4(1e-9)), F4(1.0 / 2.4)) - F4(0.055),
    ).astype(F4)


def _lum(x: np.ndarray) -> np.ndarray:
    return cv2.transform(x, LUM)


def _box(x: np.ndarray, r: int) -> np.ndarray:
    k = max(1, 2 * int(r) + 1)
    return cv2.boxFilter(x, -1, (k, k), borderType=cv2.BORDER_REFLECT_101)


def _gau(x: np.ndarray, s: float, b: int = cv2.BORDER_REFLECT_101) -> np.ndarray:
    return cv2.GaussianBlur(x, (0, 0), max(float(s), 0.05), borderType=b)


def _small(x: np.ndarray, w: int, h: int) -> np.ndarray:
    return cv2.resize(x, (max(1, int(w)), max(1, int(h))), interpolation=cv2.INTER_AREA)


def _big(x: np.ndarray, w: int, h: int) -> np.ndarray:
    return cv2.resize(x, (max(1, int(w)), max(1, int(h))), interpolation=cv2.INTER_LINEAR)


def _smooth(x: np.ndarray | float, a: float, b: float) -> np.ndarray | float:
    t = np.clip((x - a) / max(b - a, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _strips(h: int, n: int = 96) -> list[slice]:
    return [slice(a, min(a + n, h)) for a in range(0, h, n)]


def _self_guided(img: np.ndarray, r: int, eps: float) -> np.ndarray:
    m = _box(img, r)
    v = _box(img * img, r) - m * m
    np.maximum(v, 0.0, out=v)
    a = v / (v + eps)
    m -= a * m
    return _box(a, r) * img + _box(m, r)


def _guided(guide: np.ndarray, color: np.ndarray, r: int, eps: float) -> np.ndarray:
    mg = _box(guide, r)
    vg = _box(guide * guide, r) - mg * mg + eps
    out = []
    for c in cv2.split(color):
        mc = _box(c, r)
        a = (_box(guide * c, r) - mg * mc) / vg
        out.append(_box(a, r) * guide + _box(mc - a * mg, r))
    return cv2.merge(out)


def _pchip(x: np.ndarray, y: np.ndarray, q: np.ndarray) -> np.ndarray:
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    h = np.diff(x)
    d = np.diff(y) / h
    m = np.zeros_like(x)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    same = (d[1:] * d[:-1]) > 0
    m[1:-1][same] = (w1 + w2)[same] / (w1[same] / d[:-1][same] + w2[same] / d[1:][same])
    m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1)
    t = (q - x[i]) / h[i]
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h[i] * m[i + 1]


def _curve(x: np.ndarray, params: dict[str, Any]) -> np.ndarray:
    tone = params["tone"]
    ev = np.log2(np.maximum(x, 1e-7) / 0.18)
    e, c = np.array(tone["ev"], float), np.array(tone["code"], float)
    v = _pchip(e, c, np.clip(ev, e[0], e[-1]))
    return np.clip(np.where(ev < e[0], c[0] * x / (0.18 * 2.0 ** e[0]), v), 0.0, 1.0)


def _ltm_ev(b: np.ndarray, ls: float, params: dict[str, Any]) -> np.ndarray:
    ltm = params["ltm"]
    if not ltm["on"]:
        return np.zeros_like(b)
    hi = math.log2(params["sensor"]["clip"] / 0.18)
    up = ls * np.minimum(np.maximum(-b - ltm["pivot_lo"], 0.0), ltm["max_from"]) * (
        1.0 - ltm["black_keep"] * _smooth(-b, ltm["black_from"], ltm["black_to"])
    )
    return up - ltm["highlight"] * np.maximum(b - ltm["pivot_hi"], 0.0) * (
        1.0 - _smooth(b, hi - ltm["white_from"], hi)
    )


class _NoiseBank:
    """Precomputed demosaic-correlated Gaussian noise tile."""

    def __init__(self, w: int, h: int, corr: float, seed: int = 11):
        rng = np.random.default_rng(seed)
        pad_h, pad_w = max(64, min(509, h)), max(64, min(997, w))
        self.pad_h, self.pad_w = pad_h, pad_w
        self.w, self.h = w, h
        arr = rng.standard_normal((h + pad_h, w + pad_w, 3), dtype=F4)
        if corr > 0.05:
            arr = _gau(arr, corr)
        std = float(arr.std()) or 1.0
        arr *= F4(32.0 / std)
        self.arr = np.clip(np.rint(arr), -127, 127).astype(np.int8)

    def get(self, seed: int) -> np.ndarray:
        rng = np.random.default_rng([int(seed), 77])
        y = int(rng.integers(0, self.pad_h))
        x = int(rng.integers(0, self.pad_w))
        tile = self.arr[y : y + self.h, x : x + self.w]
        flips = rng.random(2)
        if flips[0] < 0.5:
            tile = tile[::-1]
        if flips[1] < 0.5:
            tile = tile[:, ::-1]
        return tile


class PhoneProcessor:
    """Smartphone ISP simulator operating on linear Rec.709 float32 arrays."""

    C0 = 2e-4

    def __init__(self, params: dict[str, Any], width: int, height: int, seed: int = 42):
        self.P = params
        self.w, self.h = int(width), int(height)
        self.k = self.w / 1920.0
        lens, sens = params["lens"], params["sensor"]
        self.bank = _NoiseBank(self.w, self.h, sens["corr_px"] * max(self.k, 0.25), seed=seed)

        yy, xx = np.mgrid[0 : self.h, 0 : self.w].astype(F4)
        cx, cy = (self.w - 1) / 2.0, (self.h - 1) / 2.0
        radius = max(math.hypot(cx, cy), 1.0)
        dx, dy = (xx - cx) / radius, (yy - cy) / radius
        r2 = dx * dx + dy * dy

        if lens["on"]:
            k_dist = lens["distort"]
            ca = lens["ca_px"] * max(self.k, 0.25) / radius
            g = (1.0 + k_dist * r2) / (1.0 + max(k_dist, 0.0) + abs(ca) + 0.0003)
            self.maps = [
                cv2.convertMaps(
                    (dx * g * (1.0 + c) * radius + cx).astype(F4),
                    (dy * g * (1.0 + c) * radius + cy).astype(F4),
                    cv2.CV_16SC2,
                )
                for c in (ca, 0.0, -ca * 0.8)
            ]
            self.soft = (lens["soft_center"] + (lens["soft_corner"] - lens["soft_center"]) * _smooth(r2, 0.2, 1.05)).astype(F4)[..., None]

        self.vig = np.exp2(-(lens["vignette_ev"] if lens["on"] else 0.0) * (r2 ** 1.15)).astype(F4)[..., None]
        self.lsc = (1.0 + sens["corner"] * (r2 ** 1.5)).astype(F4)[..., None] / F4(32.0)

        ccm = np.array(sens["ccm"], dtype=float)
        ccm /= ccm.sum(axis=1, keepdims=True)
        self.ccm = ccm
        self.icm = np.linalg.inv(ccm)

        self.n = 16383
        self.lut = _curve(np.linspace(0.0, 1.0, self.n + 1) ** 2 * params["tone"]["x_max"], params).astype(F4)

    def _lens(self, img: np.ndarray) -> np.ndarray:
        if not self.P["lens"]["on"]:
            return img
        out = cv2.merge([cv2.remap(c, a, b, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101) for c, (a, b) in zip(cv2.split(img), self.maps)])
        np.maximum(out, 0.0, out=out)
        blurred = _gau(out, max(0.35, 1.0 * self.k))
        blurred -= out
        blurred *= self.soft
        out += blurred
        return out

    def _handblur(self, img: np.ndarray, fr: dict[str, Any]) -> np.ndarray:
        shake = self.P["shake"]
        length = shake["px"] * fr["shutter"] * 50.0 * self.k
        if not shake["on"] or length < 0.25:
            return img
        seed_base = int(fr.get("seed", 42))
        r1 = np.random.default_rng([seed_base + fr["f"] // 3, 5])
        r2 = np.random.default_rng([seed_base + fr["f"] // 3 + 1, 5])
        t = (fr["f"] % 3) / 3.0
        vec = (r1.normal(size=2) * (1.0 - t) + r2.normal(size=2) * t) * length * 0.75
        n = 9
        kernel = np.zeros((n, n), F4)
        for u in np.linspace(-0.5, 0.5, 25):
            x, y = np.clip(vec * u, -3.9, 3.9) + n // 2
            i, j = int(x), int(y)
            fx, fy = x - i, y - j
            for da, db, wt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                if 0 <= j + db < n and 0 <= i + da < n:
                    kernel[j + db, i + da] += wt
        ks = float(kernel.sum())
        if ks <= 1e-6:
            return img
        return cv2.filter2D(img, -1, kernel / ks, borderType=cv2.BORDER_REFLECT_101)

    def _glare(self, img: np.ndarray) -> np.ndarray:
        g = self.P["glare"]
        if not g["on"]:
            return img
        w4, h4 = max(4, self.w // 4), max(4, self.h // 4)
        q = _small(img, w4, h4)
        np.minimum(q, g["cap"], out=q)
        lost = 0.0
        add = np.zeros_like(q)
        for sig, wt in zip(g["bloom_px"], g["bloom_w"]):
            wt_s = wt * g["strength"]
            f = max(1, int(sig * self.k / 12.0))
            t = _small(q, max(4, w4 // f), max(4, h4 // f)) if f > 1 else q
            t = _gau(t, max(0.35, sig * self.k / 4.0 / f), cv2.BORDER_CONSTANT if sig > 150 else cv2.BORDER_REPLICATE)
            add += F4(wt_s) * (_big(t, w4, h4) if f > 1 else t)
            lost += wt_s
        out = img * F4(max(0.0, 1.0 - lost))
        out += _big(add, self.w, self.h)
        return out

    def _sensor(self, img: np.ndarray, fr: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
        sens = self.P["sensor"]
        iso = float(fr["iso"])
        g2 = sens["gain"] ** 2
        a = sens["shot"] * iso / 50.0 * g2
        kc = np.array(sens["chan"], F4)
        coef_a = (a * kc).astype(F4)
        coef_b = ((sens["read_e"] * sens["shot"] * iso / 50.0) ** 2 * g2 * kc * kc).astype(F4)
        m1 = (self.icm * (2.0 ** fr["ev"])).astype(F4)
        m2 = self.ccm.astype(F4)
        wb = np.array(fr.get("wb", [1.0, 1.0, 1.0]), F4)

        seed_base = int(fr.get("seed", 42))
        n = int(fr["f"])
        z0 = self.bank.get(seed_base + n * 131)
        z1 = self.bank.get(seed_base + (n - 1) * 131)
        rho = sens["temporal"]
        w0 = F4(1.0 / math.sqrt(1.0 + rho * rho))
        w1 = F4(rho * w0)

        h2, w2 = max(2, self.h // 2), max(2, self.w // 2)
        y_out = np.empty((self.h, self.w), F4)
        c_out = np.empty((h2, w2, 3), F4)
        c0 = F4(self.C0)
        clip = F4(sens["clip"] * min(1.0, float(wb.min())))

        for sl in _strips(self.h):
            v = cv2.transform(img[sl] * self.vig[sl], m1)
            np.maximum(v, 0.0, out=v)
            if sens["on"]:
                z = z0[sl].astype(F4)
                z *= w0
                z += z1[sl].astype(F4) * w1
                z *= self.lsc[sl]
                var = v * coef_a
                var += coef_b
                z *= cv2.sqrt(np.maximum(var, 0.0))
                v += z
            v *= wb
            np.minimum(v, clip, out=v)
            v = cv2.transform(v, m2)
            v += c0
            np.maximum(v, 0.0, out=v)
            v = cv2.sqrt(v)
            y_out[sl] = cv2.transform(v, SW)
            # Safe proportional slice into half-res chroma buffer
            y0, y1 = sl.start // 2, min(h2, max(sl.start // 2 + 1, sl.stop // 2))
            if y1 > y0:
                c_out[y0:y1] = _small(v, w2, y1 - y0)

        c_out -= _small(y_out, w2, h2)[..., None]
        return y_out, c_out

    def _denoise(self, y: np.ndarray, c: np.ndarray, fr: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
        nr, sens = self.P["nr"], self.P["sensor"]
        sg = math.sqrt(sens["shot"] * float(fr["iso"]) / 50.0) * sens["gain"] / 2.0
        h2, w2 = c.shape[:2]
        if nr["on"]:
            lo_iso, hi_iso = nr["iso"]
            ramp = float(_smooth(math.log2(max(fr["iso"], 1.0)), math.log2(lo_iso), math.log2(hi_iso)))
            eps = (nr["luma"] * sg + nr["floor"]) * (nr["bright"] + (1.0 - nr["bright"]) * ramp)
            y1 = _self_guided(y, 2, eps * eps)
            y1 = _self_guided(y1, 5, (eps * nr["wide"]) ** 2)
            y1 += (y - y1) * F4(nr["keep"])
            y = y1
            w4, h4 = max(2, w2 // 2), max(2, h2 // 2)
            q = _guided(_small(y, w4, h4), _small(c, w4, h4), 3, nr["chroma_eps"])
            q = _big(q, w2, h2)
            k = float(np.clip(nr["chroma"] * ((fr["iso"] / 200.0) ** 0.3), 0.0, 1.0))
            q -= c
            q *= F4(k)
            c = c + q
        if nr["blotch"] > 0:
            seed_base = int(fr.get("seed", 42))
            for gw, gh, period, amp in ((60, 34, 9, 0.8), (120, 68, 6, 0.6)):
                j, rem = divmod(int(fr["f"]), period)
                f0 = np.random.default_rng([seed_base + gw, j]).standard_normal((gh, gw, 3), dtype=F4)
                f1 = np.random.default_rng([seed_base + gw, j + 1]).standard_normal((gh, gw, 3), dtype=F4)
                t = rem / period * math.pi / 2.0
                g = (f0 * math.cos(t) + f1 * math.sin(t)) * np.array([1.0, 0.4, 1.15], F4) * F4(amp * nr["blotch"] * sg)
                g -= cv2.transform(g, SW)[..., None]
                c = c + cv2.resize(g, (w2, h2), interpolation=cv2.INTER_CUBIC)
        return y, c

    def _tone(self, y: np.ndarray, c: np.ndarray, fr: dict[str, Any]) -> np.ndarray:
        ltm, tone = self.P["ltm"], self.P["tone"]
        lo_ev, hi_ev = self.P["indoor_ev"]
        indoor = float(_smooth(fr["ev"], lo_ev, hi_ev))
        f0 = tone["floor"][0] + (tone["floor"][1] - tone["floor"][0]) * indoor
        lut = np.sqrt(self.lut * self.lut + (F4(f0) * (1.0 - self.lut)) ** 2)

        log_l = cv2.log(np.maximum(y * y - F4(self.C0), F4(2e-6)))
        log_l *= F4(1.442695)
        log_l += F4(2.473931)
        lw, lh = max(4, self.w // 8), max(4, self.h // 8)
        g = _small(log_l, lw, lh)
        rad = max(2, int(ltm["radius"] * lw))
        m = _box(g, rad)
        var = np.maximum(_box(g * g, rad) - m * m, 0.0)
        a = var / (var + ltm["eps"])
        b = m - a * m
        log_l *= _big(_box(a, rad), self.w, self.h)
        log_l += _big(_box(b, rad), self.w, self.h)
        log_l += F4(16.0)
        log_l *= F4(4095.0 / 24.0)
        np.clip(log_l, 0.0, 4095.0, out=log_l)
        gain_lut = np.exp2(_ltm_ev(np.linspace(-16.0, 8.0, 4096), fr.get("ls", ltm["shadow"]), self.P) / 2.0).astype(F4)
        gain = gain_lut[log_l.astype(np.uint16)]

        col = self.P["color"]
        if col["on"]:
            k_blue = np.clip((c[..., 2] - c[..., 0]) * F4(8.0), 0.0, 1.0)
            k_blue *= c[..., 2] > 0
            k_blue *= F4(col["blue"] - 1.0)
            k_blue += F4(1.0)
            k_blue *= F4(col["sat"])
            c = c * k_blue[..., None]

        c_big = _big(c, self.w, self.h)
        hue_keep = F4(tone["hue_keep"])
        scale = F4(self.n / math.sqrt(tone["x_max"]))
        out = np.empty((self.h, self.w, 3), F4)
        c0 = F4(self.C0)
        for sl in _strips(self.h):
            yy = np.maximum(y[sl], F4(0.004))
            v = yy[..., None] + c_big[sl]
            np.maximum(v, 0.0, out=v)
            ge = (gain[sl] * scale * (1.0 - c0 / (2.0 * yy * yy + c0)))[..., None]
            v *= ge
            np.minimum(v, F4(self.n), out=v)
            mapped = lut[v.astype(np.uint16)]
            if hue_keep > 0:
                yg = yy * ge[..., 0]
                ratio = lut[np.minimum(yg, F4(self.n)).astype(np.uint16)] / np.maximum(yg, F4(1.0))
                alt = v * ratio[..., None]
                alt -= mapped
                alt *= hue_keep
                mapped += alt
            out[sl] = mapped
        return out

    def _finish(self, img_01: np.ndarray, fr: dict[str, Any]) -> np.ndarray:
        sh = self.P["sharpen"]
        if sh["on"]:
            lum = cv2.transform(img_01, np.array([[0.299, 0.587, 0.114]], F4))
            d = lum - _gau(lum, max(0.35, sh["r1"] * max(self.k, 0.35)))
            core = sh["core"] * (1.0 + sh["core_iso"] * math.log2(max(fr["iso"], 50.0) / 50.0))
            q = d * d
            q /= q + F4(core * core)
            d *= q * F4(sh["a1"])
            if sh["a2"] > 0:
                half = _small(lum, max(2, self.w // 2), max(2, self.h // 2))
                t = _big(_gau(half, max(0.35, sh["r2"] * max(self.k, 0.35) / 2.0)), self.w, self.h)
                d += (lum - t) * F4(sh["a2"])
            if sh["grain"] > 0:
                seed_base = int(fr.get("seed", 42))
                g = _gau(self.bank.get(seed_base + fr["f"] * 977 + 5)[..., 1].astype(F4), max(0.35, 0.75 * max(self.k, 0.4)))
                g *= (1.25 - np.clip(lum, 0.25, 1.0)) * F4(sh["grain"] / 255.0 / 32.0 * 1.9 * math.sqrt(min(fr["iso"], 800.0) / 240.0))
                img_01 = img_01 + g[..., None]
            k = np.clip((lum - F4(0.05)) * F4(1.0 / 0.27), 0.0, 1.0)
            k = k * F4(1.0 - sh["dark"]) + F4(sh["dark"])
            d *= k
            up, dn = F4(sh["lim_up"]), F4(sh["lim_dn"])
            d = np.where(d > 0, d / (1.0 + d / up), d / (1.0 - d / dn))
            img_01 = img_01 + d[..., None]
        scaled = np.clip(img_01 * F4(255.0), 0.0, 255.0)
        return np.rint(scaled).astype(np.uint8)

    def run(self, lin_rgb: np.ndarray, fr: dict[str, Any]) -> np.ndarray:
        fr_eff = dict(fr, iso=float(fr["iso"]) * self.P["sensor"]["iso_k"])
        x = lin_rgb
        if x.shape[:2] != (self.h, self.w):
            x = cv2.resize(x, (self.w, self.h), interpolation=cv2.INTER_AREA if x.shape[1] > self.w else cv2.INTER_CUBIC)
            np.maximum(x, 0.0, out=x)
        x = self._glare(self._handblur(self._lens(x), fr_eff))
        y, c = self._sensor(x, fr_eff)
        y, c = self._denoise(y, c, fr_eff)
        return self._finish(self._tone(y, c, fr_eff), fr_eff)


def _sdr_to_scene_linear(img_u8: np.ndarray) -> np.ndarray:
    """Convert display sRGB uint8 to scene-referred linear float32 anchored cleanly for PhoneProcessor."""
    lin = srgb_to_linear(img_u8.astype(F4) / F4(255.0))
    # Anchor white=1.0 gently below curve knee (~0.85 EV above mid-grey) with subtle shoulder
    return np.clip(lin * F4(1.05), 0.0, 6.0).astype(F4)


def process_sdr_array(
    img_u8: np.ndarray,
    preset: dict[str, Any] | str = "iphone14_day",
    seed: int = 42,
    strength: float = 1.0,
    ev: float | None = None,
    iso_override: float | None = None,
    frame_index: int = 1,
    processor: PhoneProcessor | None = None,
) -> np.ndarray:
    """Process an RGB uint8 image array with a calibrated smartphone preset."""
    preset_cfg = get_preset(preset) if isinstance(preset, str) else preset
    src = clamp_and_make_even(img_u8, max_px=0, min_px=32) if (img_u8.shape[0] % 2 or img_u8.shape[1] % 2 or min(img_u8.shape[:2]) < 32) else np.ascontiguousarray(img_u8, dtype=np.uint8)
    orig_h, orig_w = img_u8.shape[:2]
    h, w = src.shape[:2]

    eff_strength = float(np.clip(strength, 0.0, 1.0))
    if eff_strength <= 1e-6:
        return np.ascontiguousarray(img_u8, dtype=np.uint8).copy()

    proc = processor if (processor is not None and processor.w == w and processor.h == h) else PhoneProcessor(preset_cfg["phone"], w, h, seed=seed)
    lin = _sdr_to_scene_linear(src)
    fr = {
        "f": int(frame_index),
        "seed": int(seed),
        "ev": float(preset_cfg["default_ev"] if ev is None else ev),
        "iso": float(preset_cfg["default_iso"] if iso_override is None else iso_override),
        "shutter": float(preset_cfg["default_shutter"]),
        "ls": float(preset_cfg["default_ls"]),
        "wb": [1.0, 1.0, 1.0],
    }
    out = proc.run(lin, fr)
    if eff_strength < 1.0:
        out = np.rint(src.astype(F4) * (1.0 - eff_strength) + out.astype(F4) * eff_strength).clip(0, 255).astype(np.uint8)
    if out.shape[:2] != (orig_h, orig_w):
        out = cv2.resize(out, (orig_w, orig_h), interpolation=cv2.INTER_CUBIC)
    return out


def process_photo_file(
    src: Path | str,
    dst: Path | str,
    preset_id: str = "iphone14_day",
    seed: int = 42,
    strength: float = 1.0,
    ev: float | None = None,
    max_px: int = 2560,
    watermark: bool = False,
    compare_path: Path | str | None = None,
    quality: int | None = None,
) -> dict[str, Any]:
    """Load SDR photo, apply preset, write output (+ optional comparison sheet), return metrics."""
    t0 = time.perf_counter()
    preset = get_preset(preset_id)
    src_img = load_sdr_rgb(src, max_px=max_px)
    out_img = process_sdr_array(src_img, preset=preset, seed=seed, strength=strength, ev=ev)
    if watermark:
        out_img = apply_watermark(out_img)
    save_sdr_rgb(
        out_img,
        dst,
        quality=int(preset["jpeg_quality"] if quality is None else quality),
        recompress_passes=int(preset["recompress_passes"]),
        recompress_quality=int(preset["recompress_quality"]),
    )
    if compare_path:
        sheet = make_compare_sheet(src_img, out_img, "ORIGINAL", preset["id"].upper())
        save_sdr_rgb(sheet, compare_path, quality=90)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    return {
        "input": str(src),
        "output": str(dst),
        "preset": preset["id"],
        "width": int(out_img.shape[1]),
        "height": int(out_img.shape[0]),
        "strength": float(np.clip(strength, 0.0, 1.0)),
        "seed": int(seed),
        "elapsed_ms": elapsed_ms,
        "watermark": bool(watermark),
        "compare": str(compare_path) if compare_path else None,
    }


def process_exr_file(
    src: Path | str,
    dst: Path | str,
    preset_id: str = "iphone14_day",
    seed: int = 42,
    ev: float = 0.0,
) -> dict[str, Any]:
    """Process a linear Rec.709 EXR frame (requires optional OpenEXR package)."""
    t0 = time.perf_counter()
    preset = get_preset(preset_id)
    lin = read_exr_lazy(src)
    h, w = lin.shape[:2]
    even_h, even_w = max(2, h - (h % 2)), max(2, w - (w % 2))
    lin = lin[:even_h, :even_w]
    proc = PhoneProcessor(preset["phone"], even_w, even_h, seed=seed)
    fr = {
        "f": 1,
        "seed": int(seed),
        "ev": float(ev),
        "iso": float(preset["default_iso"]),
        "shutter": float(preset["default_shutter"]),
        "ls": float(preset["default_ls"]),
        "wb": [1.0, 1.0, 1.0],
    }
    out = proc.run(lin, fr)
    save_sdr_rgb(out, dst, quality=int(preset["jpeg_quality"]))
    return {
        "input": str(src),
        "output": str(dst),
        "preset": preset["id"],
        "width": even_w,
        "height": even_h,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 1),
    }
