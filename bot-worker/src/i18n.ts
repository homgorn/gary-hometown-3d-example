export type Lang = "en" | "ru";

export function normalizeLang(raw?: string | null): Lang {
  return (raw || "").toLowerCase().startsWith("ru") ? "ru" : "en";
}

const MESSAGES = {
  en: {
    welcome: (bal: number, bonus: number) =>
      `RealPhone Lab — serverless studio & 52-photo realism audit.\n\n` +
      `• Tap "Open Studio" to process photos right inside Telegram (free, zero server upload).\n` +
      `• Send any photo for quick guidance or open the Mini App for live before/after presets.\n` +
      `• Credits never expire (welcome bonus: ${bonus}).\n\n` +
      `Balance: ${bal} credits`,
    openStudio: "Open Mini App Studio",
    openWeb: "Website & Light Ruler",
    buyCredits: "Buy Credits (Stars)",
    choosePack: (bal: number) =>
      `Current balance: ${bal} credits.\nChoose a Telegram Stars pack (one-time, no subscription):`,
    paidOk: (credits: number, bal: number) =>
      `Payment received! Added ${credits} credits. Current balance: ${bal}.`,
    paidDup: (bal: number) =>
      `This payment was already credited earlier. Current balance: ${bal}.`,
    photoTip:
      `Instant zero-upload processing runs inside our Mini App Studio — tap below to audit brightness, Lab color cast, saturation, and try all 6 smartphone presets live with zero compression loss.`,
    videoOffline:
      `HD video processing (≤15s, ffmpeg H.264) runs on the optional Docker Python worker (` +
      `REALPHONE_API_URL is not connected yet on the Free tier). Meanwhile photo audit & all 6 presets are live and free in the Mini App!`,
    videoError: (refund: number) =>
      `Video processing failed — ${refund} credit(s) were automatically refunded.`,
    noCredits: (have: number, need: number) =>
      `Not enough credits (${have}/${need}). Top up with Telegram Stars below:`,
    privacy:
      `Privacy: The Mini App processes photos locally inside your Telegram WebView — zero uploads to our servers. Optional Docker HD/video jobs delete temp files within 10 minutes.`,
    balance: (bal: number) => `Current balance: ${bal} credits.`,
    langSet: "Language set to English.",
  },
  ru: {
    welcome: (bal: number, bonus: number) =>
      `RealPhone Lab — серверлесс-студия и аудит реализма по 52 фото.\n\n` +
      `• Нажмите «Открыть студию», чтобы обрабатывать фото прямо внутри Telegram (бесплатно, без загрузки на сервер).\n` +
      `• Пришлите любое фото за подсказкой или откройте Mini App с живым слайдером 6 пресетов.\n` +
      `• Кредиты не сгорают (приветственный бонус: ${bonus}).\n\n` +
      `Баланс: ${bal} кр.`,
    openStudio: "Открыть студию (Mini App)",
    openWeb: "Сайт и линейка 52 фото",
    buyCredits: "Купить кредиты (Stars)",
    choosePack: (bal: number) =>
      `Текущий баланс: ${bal} кр.\nВыберите пакет Telegram Stars (разово, без подписки):`,
    paidOk: (credits: number, bal: number) =>
      `Оплата прошла! Начислено ${credits} кр. Текущий баланс: ${bal}.`,
    paidDup: (bal: number) =>
      `Этот платёж уже был зачислен ранее. Текущий баланс: ${bal}.`,
    photoTip:
      `Мгновенная обработка без загрузки на сервер работает прямо в Mini App Studio — откройте её ниже для аудита теней/цвета и всех 6 пресетов «до/после».`,
    videoOffline:
      `Серверная обработка видео (≤15с, ffmpeg H.264) работает через опциональный Docker-воркер (` +
      `REALPHONE_API_URL пока не подключён на бесплатном тарифе). Фото-аудит и все 6 пресетов уже работают бесплатно в Mini App!`,
    videoError: (refund: number) =>
      `Ошибка обработки видео — ${refund} кр. автоматически возвращены на баланс.`,
    noCredits: (have: number, need: number) =>
      `Недостаточно кредитов (${have}/${need}). Пополните через Telegram Stars ниже:`,
    privacy:
      `Приватность: Mini App обрабатывает фото локально внутри WebView Telegram — без загрузки на сервер. Временные файлы опционального Docker-воркера удаляются за 10 минут.`,
    balance: (bal: number) => `Текущий баланс: ${bal} кр.`,
    langSet: "Язык переключён на русский.",
  },
} as const;

export function msg(lang: Lang) {
  return MESSAGES[lang];
}
