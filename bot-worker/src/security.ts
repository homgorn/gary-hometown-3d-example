/**
 * Security utilities for Cloudflare Workers: constant-time secret compare & SSRF-safe HTTPS validation.
 */

export function timingSafeEqual(a: string, b: string): boolean {
  if (!a || !b || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) {
    diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return diff === 0;
}

const PRIVATE_HOST_RE = /^(localhost|127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|0\.0\.0\.0|\[::1\]|\[fc|\[fd|\[fe80)/i;

export function validatePublicHttpsUrl(rawUrl: string): { ok: true; url: string } | { ok: false; reason: string } {
  if (!rawUrl || typeof rawUrl !== "string") {
    return { ok: false, reason: "missing_url" };
  }
  let parsed: URL;
  try {
    parsed = new URL(rawUrl.trim());
  } catch {
    return { ok: false, reason: "invalid_url" };
  }
  if (parsed.protocol !== "https:") {
    return { ok: false, reason: "https_required" };
  }
  if (parsed.username || parsed.password) {
    return { ok: false, reason: "credentials_forbidden" };
  }
  const host = parsed.hostname.toLowerCase();
  if (!host || host.endsWith(".local") || host.endsWith(".internal") || PRIVATE_HOST_RE.test(host)) {
    return { ok: false, reason: "private_host_forbidden" };
  }
  return { ok: true, url: parsed.toString() };
}
