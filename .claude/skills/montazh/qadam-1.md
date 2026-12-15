## 0. Даярдык
1. `Чийки/`, `Эскиздер/`, `Даяр/` папкалары жок болсо — түз.
2. Программаларды текшер: `ffmpeg -version`, `python3 -c "import faster_whisper"`, `gdown --version`. Жок болсо орнот:
   `apt-get update -qq && apt-get install -y -qq ffmpeg fonts-noto-core; pip install -q faster-whisper gdown`
   Орнотуу иштебесе (тармак жабык) — колдонуучуга айт: «Орто жөндөөсүндө Доступ к сети → Полный кылыңыз, анан жаңы сессия ачыңыз».
3. Шрифт — **Rubik** (ExtraBold, 800): `mkdir -p ~/.fonts && curl -sL -o ~/.fonts/Rubik.ttf "https://github.com/google/fonts/raw/main/ofl/rubik/Rubik%5Bwght%5D.ttf" && fc-cache -f`. Жүктөлбөсө — **Noto Sans ExtraBold** (fonts-noto-core). Шрифтте ң ө ү болушу шарт — рендерден мурун «ҮЙДӨ ОҢОЙ» деген сөз менен текшер.

## 1. Видеону алуу
- Google Drive шилтемеси: `gdown --fuzzy "<шилтеме>" -O Чийки/`. Ачылбаса: «Drive'да ⋮ → Поделиться → Все, у кого есть ссылка кылыңыз» деп сура.
- Репозиторийдин башкы бетинде же `Чийки/`де видео болсо — ошону ал (башкы бетте болсо — `Чийки/`ге жылдыр).
- `ffprobe` менен узундугун, өлчөмүн, бурулушун (rotation) текшер.

