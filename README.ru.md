# RealPhone Lab и «Старый дом в Цзяннане» (Русская документация)

[Навигация](README.md) · [English](README.en.md) · [中文原版](README.zh.md) · [Код-ревью](CODE_REVIEW.md)

Двуязычный (**RU + EN**) форк [garycaogan/gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d) с полной поддержкой **Windows**, который превращает MIT-движок эмуляции камеры смартфона (`post/phone.py`) и количественную линейку по 52 реальным фото (`review/photo_stats.csv`) в готовый коммерческий CPU-инструмент:

1. **`realphone/`** — самостоятельная Python-библиотека и CLI (работает **без Blender, без GPU и без OpenEXR** на SDR-фото): обработка `.jpg/.png/.webp`, коротких видео `.mp4/.mov/.webm` (через `ffmpeg`), линейных `.exr` и **аудит реализма** по 52 реальным фото с **6 калиброванными пресетами**.
2. **`web/`** — быстрый статический сайт на **Astro 5** под **Cloudflare Workers with Static Assets** (`realphone.r00m.ru`) с **браузерной студией без загрузки файлов на сервер**, реальными примерами «до/после», зеркальными разделами `/en/` и `/ru/`, и полной **SEO + GEO оптимизацией** (`llms.txt`, `llms-full.txt`, JSON-LD, `hreflang`, разрешение всех AI-ботов в `robots.txt`).
3. **`bot/`** — готовое ядро **Telegram-бота**: SQLite-баланс, идемпотентные пополнения **Telegram Stars (`XTR`)**, автоматический возврат кредитов при сбоях, автоудаление временных файлов (TTL 10 мин) и оффлайн-тесты.
4. **Фиксы для Windows и апстрима** — кроссплатформенные лончеры [`bl.py`](bl.py) и [`v2s.py`](v2s.py), поддержка кириллических путей Windows, фикс `.rsplit('/review/')` в `review/tools/`, фикс битой ссылки `review/NOTES.md` в `post/README.md`, `argparse` + проверка файла + подписи точек в `video-to-scene/tools/match_camera.py`.

## Быстрый старт локально

```bash
pip install -r requirements-realphone.txt pytest
python -m realphone presets --lang ru
python -m realphone photo input.jpg out.jpg --preset iphone14_day --strength 0.85 --compare cmp.jpg
python -m realphone audit input.jpg --lang ru --json
python -m realphone video clip.mp4 out.mp4 --preset pixel8_walk --max-sec 15
```

## Шесть калиброванных пресетов

- `iphone14_day` — дневной флагман (iPhone 14 Pro): мягкая дисторсия, ореол ~1.3 px, деликатный блум.
- `pixel8_walk` — съёмка с рук (Pixel 8): прохладные тени, сдержанная насыщенность, мягкие края.
- `night_corridor` — тёмный коридор / ISO 1600: приподнятый матовый чёрный (~10/255), живой шум и мыло шумодава.
- `messenger_2x` — «переслано в Telegram/WhatsApp»: тройное пережатие JPEG 4:2:0, снимающее пластик AI.
- `old_android` — бюджетный Android 2014: выраженные CA/виньетка, жёсткий шарп и узкий ДД.
- `subtle_raw` — деликатный финиш для портфолио-рендеров Blender/Unreal и предметки.

## Запуск оригинальных 3D-сцен на Windows (Blender 5.2)

Тяжёлые архивы (`laojia.blend`, `scene-tex.zip`, `cafe.blend`, `cafe.glb`, `cafe-tex.zip`) не хранятся в git — скачайте их из [Releases оригинала](https://github.com/garycaogan/gary-hometown-3d/releases), затем:

```bash
python bl.py which
python bl.py preview --mods house_in,hall --cam 0,4.52,1.22 --look -0.03,3.65,0.98 --res 480x270 --spp 16 --out out/table.jpg
python v2s.py match examples/cafe_match.json --draw out/match.jpg
```

Примечание: полный рендер 1380 кадров в Cycles 1080p требует ~10 ГБ VRAM (на 9 облачных T4 у автора вышло ~$11 за финал / ~$34 с тестами).

## Живые ссылки, вики и роадмап

- Сайт и браузерная студия: `https://realphone.r00m.ru/ru/`
- Интерактивный 3D / 3DGS вьюер (`WASD`, `.GLB`/`.SPZ`/`.PLY`): `https://realphone.r00m.ru/ru/showcase/3d-prosmotr/`
- Фото → 3D `.GLB` (Вариант Б, TRELLIS.2 MIT): `https://realphone.r00m.ru/ru/tools/foto-v-3d/`
- Видео → 3DGS-тур (Вариант В, DA3 + Spark): `https://realphone.r00m.ru/ru/tools/video-v-3d-tur/` · Демо: `https://realphone.r00m.ru/tour/?demo=cafe&lang=ru`
- Telegram Mini App: `https://realphone.r00m.ru/tma/`
- Серверлесс-бот API (`grammY` + D1 `realphone-bot-db`): `https://realphone-bot.r00m.ru/api/health` · `/api/roadmap`
- Дип-рисёрч (дек. 2026, видео → 3D с ходьбой и 3DGS): [docs/research/2026-12-walkable-3d-and-3dgs.md](docs/research/2026-12-walkable-3d-and-3dgs.md)
- Роадмап (варианты А / Б / В / Г): [ROADMAP.md](ROADMAP.md) · Вики: [docs/wiki/Home.ru.md](docs/wiki/Home.ru.md)

## Документация и деплой

- Разбор правок и линейка из 52 фото: [docs/ru/adjustments-and-ruler.md](docs/ru/adjustments-and-ruler.md)
- Деплой сайта на Cloudflare (`realphone.r00m.ru`) + SEO/GEO чеклист: [docs/ru/cloudflare-deploy.md](docs/ru/cloudflare-deploy.md)
- Настройка Telegram-бота: [bot/README.md](bot/README.md)
- Spec Kit (SDD): [`.specify/memory/constitution.md`](.specify/memory/constitution.md), [`specs/001-realphone-mvp/`](specs/001-realphone-mvp/spec.md), [`specs/002-cloudflare-web-seo-geo/`](specs/002-cloudflare-web-seo-geo/spec.md)

## Лицензии и атрибуция

Код — **MIT** ([LICENSE](LICENSE), сохраняется `Copyright (c) 2026 Gary (曹淦)`). Сцены, текстуры, документация, `review/photo_stats.csv` и демо-изображения — **CC BY 4.0** ([LICENSE-场景和文档.md](LICENSE-场景和文档.md)), с обязательной ссылкой на оригинал (`«江南老家，Gary 曹淦»` / `«照着 AI 视频建三维，Gary 曹淦»`, https://github.com/garycaogan/gary-hometown-3d).
