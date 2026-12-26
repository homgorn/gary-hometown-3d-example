/**
 * Official Telegram Mini App `initData` HMAC-SHA256 verification using Web Crypto.
 * Spec: secret_key = HMAC_SHA256(key="WebAppData", message=BOT_TOKEN)
 *       check_hash = HMAC_SHA256(key=secret_key, message=sorted_data_check_string)
 */

export interface VerifiedInitData {
  valid: boolean;
  reason?: string;
  user?: {
    id: number;
    first_name?: string;
    username?: string;
    language_code?: string;
  };
  authDate?: number;
}

function toHex(buf: ArrayBuffer): string {
  const bytes = new Uint8Array(buf);
  let out = "";
  for (let i = 0; i < bytes.length; i++) {
    out += bytes[i].toString(16).padStart(2, "0");
  }
  return out;
}

function timingSafeEqualHex(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) {
    diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return diff === 0;
}

export async function validateTelegramInitData(
  initDataRaw: string,
  botToken: string,
  options: { maxAgeSec?: number; nowSec?: number } = {},
): Promise<VerifiedInitData> {
  if (!initDataRaw || !botToken) {
    return { valid: false, reason: "missing_input" };
  }

  const params = new URLSearchParams(initDataRaw);
  const hash = params.get("hash");
  if (!hash || !/^[0-9a-fA-F]{64}$/.test(hash)) {
    return { valid: false, reason: "missing_or_invalid_hash" };
  }
  params.delete("hash");

  const dataCheckString = Array.from(params.entries())
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([k, v]) => `${k}=${v}`)
    .join("\n");

  const encoder = new TextEncoder();

  // Official Telegram rule: "WebAppData" is the HMAC KEY, botToken is the MESSAGE.
  const webAppKey = await crypto.subtle.importKey(
    "raw",
    encoder.encode("WebAppData"),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const secretKeyBytes = await crypto.subtle.sign("HMAC", webAppKey, encoder.encode(botToken));

  const sigKey = await crypto.subtle.importKey(
    "raw",
    secretKeyBytes,
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const sigBytes = await crypto.subtle.sign("HMAC", sigKey, encoder.encode(dataCheckString));
  const computedHex = toHex(sigBytes);

  if (!timingSafeEqualHex(computedHex, hash.toLowerCase())) {
    return { valid: false, reason: "bad_signature" };
  }

  const authDate = Number(params.get("auth_date") || "0");
  const nowSec = options.nowSec ?? Math.floor(Date.now() / 1000);
  const maxAgeSec = options.maxAgeSec ?? 86400;
  if (!Number.isFinite(authDate) || authDate <= 0) {
    return { valid: false, reason: "missing_auth_date" };
  }
  if (nowSec - authDate > maxAgeSec || authDate - nowSec > 300) {
    return { valid: false, reason: "expired_auth_date" };
  }

  const userRaw = params.get("user");
  if (!userRaw) {
    return { valid: false, reason: "missing_user" };
  }
  try {
    const user = JSON.parse(userRaw);
    if (!user || typeof user.id !== "number") {
      return { valid: false, reason: "invalid_user" };
    }
    return { valid: true, user, authDate };
  } catch {
    return { valid: false, reason: "invalid_user_json" };
  }
}
