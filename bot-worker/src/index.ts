import { Bot, InlineKeyboard, webhookCallback } from "grammy";
import { validateTelegramInitData } from "./auth";
import { getPack, STARS_PACKS } from "./catalog";
import {
  completeGenJob,
  createGenJob,
  ensureUser,
  failGenJobAndRefund,
  getPublishedAsset,
  grantStarsPayment,
  setGenJobExternalId,
  setUserLang,
} from "./db";
import type { Env } from "./env";
import { msg, normalizeLang, type Lang } from "./i18n";
import { submitRunPodJob } from "./runpod";
import { timingSafeEqual, validatePublicHttpsUrl } from "./security";

let cachedBotInfo: Bot["botInfo"] | undefined;

function corsHeaders(request: Request, env: Env): Record<string, string> {
  const origin = request.headers.get("Origin") || "";
  const allowed = (env.ALLOWED_ORIGINS || "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const headers: Record<string, string> = {
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Telegram-Init-Data",
    "Access-Control-Max-Age": "86400",
    Vary: "Origin",
  };
  if (allowed.includes(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
  }
  return headers;
}

function json(data: unknown, status: number, extraHeaders: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...extraHeaders },
  });
}

function buildStarsKeyboard(lang: Lang): InlineKeyboard {
  const kb = new InlineKeyboard();
  for (const p of STARS_PACKS) {
    const label = lang === "ru" ? `${p.labelRu} — ${p.stars} ⭐` : `${p.labelEn} — ${p.stars} ⭐`;
    kb.text(label, `buy:${p.id}`).row();
  }
  return kb;
}

function buildMainKeyboard(lang: Lang, env: Env): InlineKeyboard {
  const t = msg(lang);
  const tmaUrl = `${env.WEB_APP_URL}${env.WEB_APP_URL.includes("?") ? "&" : "?"}lang=${lang}`;
  const siteUrl = `${env.WEB_SITE_URL.replace(/\/$/, "")}/${lang}/`;
  return new InlineKeyboard()
    .webApp(t.openStudio, tmaUrl)
    .row()
    .text(t.buyCredits, "menu:buy")
    .url(t.openWeb, siteUrl)
    .row()
    .text("🇬🇧 EN", "lang:en")
    .text("🇷🇺 RU", "lang:ru");
}

async function createStarsInvoiceLink(
  botToken: string,
  userId: number,
  packId: string,
  lang: Lang,
): Promise<string> {
  const pack = getPack(packId);
  if (!pack) throw new Error("Invalid pack");
  const title = lang === "ru" ? pack.labelRu : pack.labelEn;
  const description = lang === "ru" ? pack.descRu : pack.descEn;
  const res = await fetch(`https://api.telegram.org/bot${botToken}/createInvoiceLink`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title,
      description,
      payload: JSON.stringify({ packId: pack.id, credits: pack.credits, userId }),
      provider_token: "", // MUST be empty string for Telegram Stars (XTR)
      currency: "XTR",
      prices: [{ label: title, amount: pack.stars }],
    }),
  });
  const data = (await res.json()) as { ok: boolean; result?: string; description?: string };
  if (!data.ok || !data.result) {
    throw new Error(data.description || "Telegram createInvoiceLink failed");
  }
  return data.result;
}

function createBot(env: Env): Bot {
  const bot = new Bot(env.BOT_TOKEN!, { botInfo: cachedBotInfo });
  const bonus = Number(env.SIGNUP_BONUS_CREDITS || "3");

  bot.command("start", async (ctx) => {
    const from = ctx.from;
    if (!from) return;
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    await ctx.reply(msg(user.lang).welcome(user.balance, bonus), {
      reply_markup: buildMainKeyboard(user.lang, env),
    });
  });

  bot.command("balance", async (ctx) => {
    const from = ctx.from;
    if (!from) return;
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    await ctx.reply(msg(user.lang).balance(user.balance), {
      reply_markup: buildStarsKeyboard(user.lang),
    });
  });

  bot.command("privacy", async (ctx) => {
    const from = ctx.from;
    if (!from) return;
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    await ctx.reply(msg(user.lang).privacy);
  });

  bot.callbackQuery(/^lang:(en|ru)$/, async (ctx) => {
    const lang = ctx.match[1] as Lang;
    await ensureUser(env.DB, ctx.from.id, lang, ctx.from.username, bonus);
    await setUserLang(env.DB, ctx.from.id, lang);
    await ctx.answerCallbackQuery(msg(lang).langSet);
    await ctx.reply(msg(lang).langSet, { reply_markup: buildMainKeyboard(lang, env) });
  });

  bot.callbackQuery("menu:buy", async (ctx) => {
    const user = await ensureUser(env.DB, ctx.from.id, ctx.from.language_code, ctx.from.username, bonus);
    await ctx.answerCallbackQuery();
    await ctx.reply(msg(user.lang).choosePack(user.balance), {
      reply_markup: buildStarsKeyboard(user.lang),
    });
  });

  bot.callbackQuery(/^buy:(.+)$/, async (ctx) => {
    const packId = ctx.match[1];
    const pack = getPack(packId);
    if (!pack) {
      await ctx.answerCallbackQuery({ text: "Unknown pack", show_alert: true });
      return;
    }
    const user = await ensureUser(env.DB, ctx.from.id, ctx.from.language_code, ctx.from.username, bonus);
    await ctx.answerCallbackQuery();
    const title = user.lang === "ru" ? pack.labelRu : pack.labelEn;
    const desc = user.lang === "ru" ? pack.descRu : pack.descEn;
    await ctx.replyWithInvoice(title, desc, JSON.stringify({ packId: pack.id, credits: pack.credits, userId: user.user_id }), "XTR", [
      { label: title, amount: pack.stars },
    ]);
  });

  bot.on("pre_checkout_query", async (ctx) => {
    try {
      const payload = JSON.parse(ctx.preCheckoutQuery.invoice_payload || "{}");
      const pack = getPack(String(payload.packId || ""));
      if (!pack || ctx.preCheckoutQuery.currency !== "XTR" || ctx.preCheckoutQuery.total_amount !== pack.stars) {
        await ctx.answerPreCheckoutQuery(false, { error_message: "Invalid invoice parameters." });
        return;
      }
      await ctx.answerPreCheckoutQuery(true);
    } catch {
      await ctx.answerPreCheckoutQuery(false, { error_message: "Invalid invoice payload." });
    }
  });

  bot.on("message:successful_payment", async (ctx) => {
    const sp = ctx.message.successful_payment;
    const from = ctx.from;
    if (!from) return;
    const payload = JSON.parse(sp.invoice_payload || "{}");
    const pack = getPack(String(payload.packId || ""));
    const credits = pack?.credits ?? Number(payload.credits || 0);
    if (credits <= 0) return;
    const { granted, balance } = await grantStarsPayment(
      env.DB,
      from.id,
      credits,
      sp.telegram_payment_charge_id,
      bonus,
    );
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    await ctx.reply(granted ? msg(user.lang).paidOk(credits, balance) : msg(user.lang).paidDup(balance));
  });

  bot.on("message:photo", async (ctx) => {
    const from = ctx.from;
    if (!from) return;
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    await ctx.reply(msg(user.lang).photoTip, {
      reply_markup: buildMainKeyboard(user.lang, env),
    });
  });

  bot.on("message:video", async (ctx) => {
    const from = ctx.from;
    if (!from) return;
    const user = await ensureUser(env.DB, from.id, from.language_code, from.username, bonus);
    if (!env.REALPHONE_API_URL) {
      await ctx.reply(msg(user.lang).videoOffline, {
        reply_markup: buildMainKeyboard(user.lang, env),
      });
      return;
    }
    await ctx.reply(msg(user.lang).photoTip, {
      reply_markup: buildMainKeyboard(user.lang, env),
    });
  });

  return bot;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    const cors = corsHeaders(request, env);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: cors });
    }

    if (url.pathname === "/" || url.pathname === "/health" || url.pathname === "/api/health") {
      return json(
        {
          ok: true,
          service: "realphone-bot",
          bot_configured: Boolean(env.BOT_TOKEN),
          docker_api_configured: Boolean(env.REALPHONE_API_URL),
          runpod_trellis_configured: Boolean(env.RUNPOD_API_KEY && env.RUNPOD_TRELLIS_ENDPOINT_ID),
          runpod_3dgs_configured: Boolean(env.RUNPOD_API_KEY && env.RUNPOD_3DGS_ENDPOINT_ID),
          r2_configured: Boolean(env.PUBLIC_R2_BASE_URL),
          packs: STARS_PACKS.map((p) => ({ id: p.id, credits: p.credits, stars: p.stars })),
        },
        200,
        cors,
      );
    }

    if (url.pathname === "/api/roadmap" && request.method === "GET") {
      try {
        const [roadmap, research, scenes] = await Promise.all([
          env.DB.prepare("SELECT * FROM roadmap_items ORDER BY phase, id").all(),
          env.DB.prepare("SELECT * FROM research_docs ORDER BY updated_at DESC, id").all(),
          env.DB.prepare("SELECT * FROM viewer_scenes ORDER BY is_builtin DESC, id").all(),
        ]);
        return json(
          {
            ok: true,
            roadmap: roadmap.results,
            research: research.results,
            scenes: scenes.results,
          },
          200,
          cors,
        );
      } catch (err) {
        return json({ ok: false, error: err instanceof Error ? err.message : "db_error" }, 500, cors);
      }
    }

    // Public asset metadata for shareable /tour/?id=<slug> & /en/showcase/3d-viewer/
    if (url.pathname.startsWith("/api/assets/") && request.method === "GET") {
      const slug = decodeURIComponent(url.pathname.slice("/api/assets/".length)).replace(/[^a-zA-Z0-9_-]/g, "");
      if (!slug) return json({ ok: false, error: "invalid_slug" }, 400, cors);
      const asset = await getPublishedAsset(env.DB, slug);
      if (!asset) return json({ ok: false, error: "not_found" }, 404, cors);
      return json({ ok: true, asset }, 200, cors);
    }

    // Async Option Б (TRELLIS.2 img2glb) & Option В (DA3/gsplat vid2tour) submission
    if ((url.pathname === "/api/gen/photo-to-glb" || url.pathname === "/api/gen/video-to-tour") && request.method === "POST") {
      const isVideo = url.pathname === "/api/gen/video-to-tour";
      const kind = isVideo ? "vid2tour" : "img2glb";
      const endpointId = isVideo ? env.RUNPOD_3DGS_ENDPOINT_ID : env.RUNPOD_TRELLIS_ENDPOINT_ID;
      if (!env.BOT_TOKEN || !env.RUNPOD_API_KEY || !endpointId || !env.RUNPOD_WEBHOOK_SECRET) {
        return json(
          {
            ok: false,
            error: "gpu_backend_not_configured",
            needs: ["BOT_TOKEN", "RUNPOD_API_KEY", isVideo ? "RUNPOD_3DGS_ENDPOINT_ID" : "RUNPOD_TRELLIS_ENDPOINT_ID", "RUNPOD_WEBHOOK_SECRET"],
          },
          503,
          cors,
        );
      }

      const body = (await request.json().catch(() => ({}))) as {
        initData?: string;
        inputUrl?: string;
        title?: string;
        seed?: number;
        maxFrames?: number;
        isPublic?: boolean;
      };
      const initData = body.initData || request.headers.get("X-Telegram-Init-Data") || "";
      const verified = await validateTelegramInitData(initData, env.BOT_TOKEN);
      if (!verified.valid || !verified.user) {
        return json({ ok: false, error: "unauthorized", reason: verified.reason }, 401, cors);
      }

      const urlCheck = validatePublicHttpsUrl(body.inputUrl || "");
      if (!urlCheck.ok) {
        return json({ ok: false, error: "invalid_input_url", reason: urlCheck.reason }, 400, cors);
      }

      const cost = isVideo ? Number(env.VID2TOUR_COST || "300") : Number(env.IMG2GLB_COST || "25");
      await ensureUser(env.DB, verified.user.id, verified.user.language_code, verified.user.username, Number(env.SIGNUP_BONUS_CREDITS || "3"));
      const created = await createGenJob(
        env.DB,
        verified.user.id,
        kind,
        urlCheck.url,
        { title: (body.title || "").slice(0, 80), seed: Number(body.seed || 42), maxFrames: Math.min(64, Math.max(8, Number(body.maxFrames || 36))), isPublic: Boolean(body.isPublic) },
        cost,
      );
      if (!created.ok || !created.jobId) {
        return json({ ok: false, error: "insufficient_credits", balance: created.balance, required: cost }, 402, cors);
      }

      const botBase = (env.BOT_PUBLIC_URL || `${url.protocol}//${url.host}`).replace(/\/$/, "");
      const webhookUrl = `${botBase}/webhooks/runpod?jobId=${encodeURIComponent(created.jobId)}&secret=${encodeURIComponent(env.RUNPOD_WEBHOOK_SECRET)}`;
      try {
        const rp = await submitRunPodJob({
          apiKey: env.RUNPOD_API_KEY,
          endpointId,
          webhookUrl,
          input: isVideo
            ? { video_url: urlCheck.url, job_id: created.jobId, max_frames: Math.min(64, Math.max(8, Number(body.maxFrames || 36))) }
            : { image_url: urlCheck.url, job_id: created.jobId, seed: Number(body.seed || 42), texture_size: 2048, decimation_target: 200000 },
        });
        await setGenJobExternalId(env.DB, created.jobId, rp.id);
        return json({ ok: true, jobId: created.jobId, externalId: rp.id, status: "running", balance: created.balance }, 202, cors);
      } catch (err) {
        const refunded = await failGenJobAndRefund(env.DB, created.jobId, err instanceof Error ? err.message : "runpod_submit_failed");
        return json({ ok: false, error: "dispatch_failed", refunded, balance: created.balance + refunded }, 502, cors);
      }
    }

    // Authenticated job status polling
    if (url.pathname === "/api/gen/status" && request.method === "GET") {
      const jobId = url.searchParams.get("jobId") || "";
      if (!jobId) return json({ ok: false, error: "missing_job_id" }, 400, cors);
      const job = await env.DB.prepare(
        "SELECT job_id, kind, status, asset_slug, error_code, created_at, updated_at FROM gen_jobs WHERE job_id = ?",
      )
        .bind(jobId)
        .first<Record<string, unknown>>();
      if (!job) return json({ ok: false, error: "not_found" }, 404, cors);
      return json(
        {
          ok: true,
          job,
          tourUrl: job.asset_slug ? `${env.WEB_SITE_URL.replace(/\/$/, "")}/tour/?id=${job.asset_slug}` : null,
        },
        200,
        cors,
      );
    }

    // RunPod async completion webhook (constant-time secret verification + atomic refund on fail)
    if (url.pathname === "/webhooks/runpod" && request.method === "POST") {
      if (!env.RUNPOD_WEBHOOK_SECRET) return json({ ok: false, error: "webhook_not_configured" }, 503);
      const secret = url.searchParams.get("secret") || request.headers.get("X-RunPod-Webhook-Secret") || "";
      if (!timingSafeEqual(secret, env.RUNPOD_WEBHOOK_SECRET)) {
        return json({ ok: false, error: "unauthorized" }, 401);
      }
      const jobId = url.searchParams.get("jobId") || "";
      const body = (await request.json().catch(() => ({}))) as {
        status?: string;
        error?: string;
        output?: {
          glb_url?: string;
          splat_url?: string;
          thumb_url?: string;
          size_bytes?: number;
          kind?: string;
          title?: string;
        };
      };
      if (!jobId) return json({ ok: false, error: "missing_job_id" }, 400);

      if (body.status === "COMPLETED" && body.output && (body.output.glb_url || body.output.splat_url)) {
        const slug = `s-${jobId.slice(0, 10)}`;
        const isTour = Boolean(body.output.splat_url);
        await completeGenJob(env.DB, jobId, {
          slug,
          title: body.output.title || (isTour ? "3DGS Room Tour" : "TRELLIS.2 3D Asset"),
          kind: isTour ? "tour_3dgs" : "glb",
          splatUrl: body.output.splat_url || null,
          glbUrl: body.output.glb_url || null,
          thumbUrl: body.output.thumb_url || null,
          sizeBytes: Number(body.output.size_bytes || 0),
          isPublic: false,
        });
        return json({ ok: true, slug, status: "completed" }, 200);
      }
      if (body.status === "FAILED" || body.status === "CANCELLED" || body.status === "TIMED_OUT") {
        const refunded = await failGenJobAndRefund(env.DB, jobId, body.error || body.status);
        return json({ ok: true, status: "failed", refunded }, 200);
      }
      return json({ ok: true, ignored: true, status: body.status || "unknown" }, 200);
    }

    // Mini App: get user profile & credit balance (HMAC verified)
    if (url.pathname === "/api/me" && request.method === "POST") {
      if (!env.BOT_TOKEN) return json({ error: "bot_not_configured" }, 503, cors);
      const body = (await request.json().catch(() => ({}))) as { initData?: string };
      const initData = body.initData || request.headers.get("X-Telegram-Init-Data") || "";
      const verified = await validateTelegramInitData(initData, env.BOT_TOKEN);
      if (!verified.valid || !verified.user) {
        return json({ error: "unauthorized", reason: verified.reason }, 401, cors);
      }
      const user = await ensureUser(
        env.DB,
        verified.user.id,
        verified.user.language_code,
        verified.user.username,
        Number(env.SIGNUP_BONUS_CREDITS || "3"),
      );
      return json({ user: { id: user.user_id, lang: user.lang, balance: user.balance }, packs: STARS_PACKS }, 200, cors);
    }

    // Mini App: create Telegram Stars (XTR) invoice link (HMAC verified)
    if (url.pathname === "/api/create-invoice" && request.method === "POST") {
      if (!env.BOT_TOKEN) return json({ error: "bot_not_configured" }, 503, cors);
      const body = (await request.json().catch(() => ({}))) as { initData?: string; packId?: string; lang?: string };
      const initData = body.initData || request.headers.get("X-Telegram-Init-Data") || "";
      const verified = await validateTelegramInitData(initData, env.BOT_TOKEN);
      if (!verified.valid || !verified.user) {
        return json({ error: "unauthorized", reason: verified.reason }, 401, cors);
      }
      const pack = getPack(body.packId || "");
      if (!pack) {
        return json({ error: "invalid_pack" }, 400, cors);
      }
      const lang = normalizeLang(body.lang || verified.user.language_code);
      try {
        const invoiceLink = await createStarsInvoiceLink(env.BOT_TOKEN, verified.user.id, pack.id, lang);
        return json({ invoiceLink, pack }, 200, cors);
      } catch (err) {
        return json({ error: "invoice_failed", message: err instanceof Error ? err.message : String(err) }, 502, cors);
      }
    }

    // Telegram Bot Webhook (grammY cloudflare-mod adapter + secretToken verification)
    if (url.pathname === "/webhook" && request.method === "POST") {
      if (!env.BOT_TOKEN) {
        return json({ error: "BOT_TOKEN not configured yet" }, 503);
      }
      try {
        const bot = createBot(env);
        if (!cachedBotInfo) {
          await bot.init();
          cachedBotInfo = bot.botInfo;
        }
        const handler = webhookCallback(bot, "cloudflare-mod", {
          secretToken: env.BOT_SECRET_TOKEN || undefined,
        });
        return await handler(request);
      } catch (err) {
        console.error("Webhook error:", err);
        return json({ error: "webhook_error" }, 500);
      }
    }

    return json({ error: "not_found" }, 404, cors);
  },
};
