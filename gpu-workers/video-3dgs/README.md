# Video → Walkable 3DGS Room Tour RunPod Worker (Option В)

Uses **ByteDance Depth Anything 3 (`DA3NESTED-GIANT-LARGE`, `infer_gs=True`)** to estimate poses, depth, a **Gaussian Splat `.ply`**, AND a companion **`.glb` proxy mesh** in a single forward pass — uploaded to **Cloudflare R2** and streamed inside `https://realphone.r00m.ru/tour/?id=<slug>` via **Three.js + Spark 2.0**.

## Enable Cloudflare R2 First
In Cloudflare Dashboard → **R2 Object Storage** → enable R2 → create bucket `realphone-3d-assets` with CORS:
```json
[{ "AllowedOrigins": ["https://realphone.r00m.ru"], "AllowedMethods": ["GET","HEAD"], "AllowedHeaders": ["*"] }]
```

## Required Secrets (`bot-worker/`)
```powershell
wrangler secret put RUNPOD_API_KEY
wrangler secret put RUNPOD_3DGS_ENDPOINT_ID
wrangler secret put RUNPOD_WEBHOOK_SECRET
```
