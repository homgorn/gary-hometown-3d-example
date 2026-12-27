import assert from "node:assert/strict";
import { webcrypto } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import ts from "typescript";

if (!globalThis.crypto) globalThis.crypto = webcrypto;

function loadTsModule(relPath) {
  const full = path.resolve(relPath);
  const src = fs.readFileSync(full, "utf8");
  const { outputText } = ts.transpileModule(src, {
    compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
  });
  const encoded = Buffer.from(outputText, "utf8").toString("base64");
  return import(`data:text/javascript;base64,${encoded}`);
}

async function signInitData(paramsObj, botToken) {
  const params = new URLSearchParams(paramsObj);
  const dcs = Array.from(params.entries())
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([k, v]) => `${k}=${v}`)
    .join("\n");
  const enc = new TextEncoder();
  const wk = await crypto.subtle.importKey("raw", enc.encode("WebAppData"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const secret = await crypto.subtle.sign("HMAC", wk, enc.encode(botToken));
  const sk = await crypto.subtle.importKey("raw", secret, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", sk, enc.encode(dcs));
  const hex = Array.from(new Uint8Array(sig))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
  params.set("hash", hex);
  return params.toString();
}

test("validateTelegramInitData accepts valid signature and rejects tampering, wrong token, and expiry", async () => {
  const { validateTelegramInitData } = await loadTsModule("src/auth.ts");
  const token = "123456:TEST_TOKEN_ABC";
  const now = 1766780000;
  const userJson = JSON.stringify({ id: 424242, username: "demo", language_code: "ru" });

  const validRaw = await signInitData({ auth_date: String(now - 60), query_id: "AAH", user: userJson }, token);
  const ok = await validateTelegramInitData(validRaw, token, { nowSec: now });
  assert.equal(ok.valid, true);
  assert.equal(ok.user?.id, 424242);
  assert.equal(ok.user?.language_code, "ru");

  const wrongTok = await validateTelegramInitData(validRaw, "999999:OTHER_TOKEN", { nowSec: now });
  assert.equal(wrongTok.valid, false);
  assert.equal(wrongTok.reason, "bad_signature");

  const tampered = validRaw.replace("424242", "424243");
  const badSig = await validateTelegramInitData(tampered, token, { nowSec: now });
  assert.equal(badSig.valid, false);

  const expiredRaw = await signInitData({ auth_date: String(now - 90000), user: userJson }, token);
  const expired = await validateTelegramInitData(expiredRaw, token, { nowSec: now });
  assert.equal(expired.valid, false);
  assert.equal(expired.reason, "expired_auth_date");
});

test("catalog returns expected Telegram Stars packs", async () => {
  const { STARS_PACKS, getPack } = await loadTsModule("src/catalog.ts");
  assert.equal(STARS_PACKS.length, 5);
  assert.equal(getPack("creator_100")?.stars, 490);
  assert.equal(getPack("img2glb_1")?.stars, 75);
  assert.equal(getPack("vid2tour_1")?.stars, 900);
  assert.equal(getPack("missing"), undefined);
});

test("security helpers block SSRF URLs and compare secrets safely", async () => {
  const { timingSafeEqual, validatePublicHttpsUrl } = await loadTsModule("src/security.ts");
  assert.equal(timingSafeEqual("abc123", "abc123"), true);
  assert.equal(timingSafeEqual("abc123", "abc124"), false);
  assert.equal(timingSafeEqual("abc", "abcd"), false);

  assert.equal(validatePublicHttpsUrl("https://example.com/room.mp4").ok, true);
  assert.equal(validatePublicHttpsUrl("http://example.com/room.mp4").ok, false);
  assert.equal(validatePublicHttpsUrl("https://127.0.0.1/a.png").ok, false);
  assert.equal(validatePublicHttpsUrl("https://192.168.1.10/a.png").ok, false);
  assert.equal(validatePublicHttpsUrl("https://localhost:8080/x").ok, false);
});

test("buildRunPodPayload formats webhook async job correctly", async () => {
  const { buildRunPodPayload } = await loadTsModule("src/runpod.ts");
  const p = buildRunPodPayload({ image_url: "https://example.com/x.png" }, "https://realphone-bot.r00m.ru/webhooks/runpod");
  assert.deepEqual(p, {
    input: { image_url: "https://example.com/x.png" },
    webhook: "https://realphone-bot.r00m.ru/webhooks/runpod",
  });
});
