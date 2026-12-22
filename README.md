# montazh — телефон менен видео монтаж (Claude Code)

Айкумуш Жаныбаеванын «Телефон менен монтаж» сабагынын шаблону.

1. **Use this template** → Create a new repository → аты `montazh` → **Private**.
2. Claude → Code → репозиторийди кошуңуз, «Монтаж» ортосун түзүңүз (тармак: **Полный**).
3. Скрипт настройки:
   apt-get update -qq && apt-get install -y -qq ffmpeg fonts-noto-core && pip install -q faster-whisper gdown || true
4. Видео: 25 МБ'га чейин — `Чийки/` папкасына (Add file → Upload files), чоңураак — Google Drive шилтемеси.
5. Claude'га жазыңыз: «Видеону монтажда» + шилтеме + текст.

Папкалар: `Чийки/` — баштапкы видео · `Эскиздер/` — кадрлар · `Даяр/` — даяр видео.
