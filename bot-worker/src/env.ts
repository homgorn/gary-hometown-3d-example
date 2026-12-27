export interface Env {
  DB: D1Database;
  BOT_TOKEN?: string;
  BOT_SECRET_TOKEN?: string;
  REALPHONE_API_URL?: string;
  REALPHONE_API_SECRET?: string;
  RUNPOD_API_KEY?: string;
  RUNPOD_TRELLIS_ENDPOINT_ID?: string;
  RUNPOD_3DGS_ENDPOINT_ID?: string;
  RUNPOD_WEBHOOK_SECRET?: string;
  PUBLIC_R2_BASE_URL?: string;
  WEB_APP_URL: string;
  WEB_SITE_URL: string;
  BOT_PUBLIC_URL?: string;
  ALLOWED_ORIGINS: string;
  SIGNUP_BONUS_CREDITS: string;
  PHOTO_HD_COST: string;
  VIDEO_HD_COST: string;
  IMG2GLB_COST?: string;
  VID2TOUR_COST?: string;
}
