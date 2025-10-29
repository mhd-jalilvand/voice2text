# voice2text — FastAPI + faster-whisper (Docker)

A production-ready API and minimal web UI for converting voice to text using faster-whisper. Includes Dockerfile and docker-compose.

- Upload audio files (wav/mp3/m4a/webm/ogg/…)
- Built-in web UI with file upload and microphone recording
- Endpoint to return both original transcription and translation
- Auto language detection, with option to force Persian (`fa`) for better accuracy
- Conditional translation: if input is Persian → translate to English (Whisper), else → translate to Persian (text translator)
- CPU by default; GPU acceleration with NVIDIA is supported

---

## فارسی

### قابلیت‌ها
- آپلود فایل صوتی یا ضبط مستقیم با میکروفون در UI
- تبدیل به متن به همراه segmentها (زمان شروع/پایان)
- اگر ورودی فارسی باشد: ترجمه به انگلیسی با Whisper
- اگر ورودی غیر فارسی باشد: ترجمه متن به فارسی (deep-translator)
- امکان اجبار زبان فارسی برای دقت بهتر

### اجرای سریع با docker-compose
```bash
docker compose up -d --build
```
- UI: http://localhost:9000/ یا http://localhost:9000/ui
- مستندات API: http://localhost:9000/docs
- سلامت سرویس: http://localhost:9000/health

### اجرای مستقیم Docker
```bash
docker build -t voice2text:latest .
docker run --rm -p 8000:8000 \
  -e WHISPER_MODEL=small \
  -e DEVICE=cpu \
  -e WHISPER_COMPUTE_TYPE=int8 \
  -v model-cache:/root/.cache \
  voice2text:latest
```
- UI: http://localhost:8000/

### استفاده از API
- `POST /transcribe` — فقط تبدیل به متن
  - فیلدها: `audio`, `language?`, `task?`, `initial_prompt?`, `vad_filter?`
- `POST /transcribe-both` — خروجی همزمان «متن اصلی» و «ترجمه»
  - فیلدها: `audio`, `language?`, `initial_prompt?`, `vad_filter?`, `force_fa?`

نمونه درخواست (compose روی پورت 9000):
```bash
# تبدیل ساده
curl -X POST "http://localhost:9000/transcribe" \
  -F "audio=@/path/to/audio.mp3"

# اجباری کردن زبان فارسی
curl -X POST "http://localhost:9000/transcribe" \
  -F "audio=@/path/to/audio.wav" \
  -F "language=fa"

# دریافت همزمان متن و ترجمه (در UI هم استفاده می‌شود)
curl -X POST "http://localhost:9000/transcribe-both" \
  -F "audio=@/path/to/audio.m4a" \
  -F "force_fa=true"
```

### متغیرهای محیطی مهم
- `WHISPER_MODEL` (پیش‌فرض: `small`) — `tiny`, `base`, `small`, `medium`, `large-v3`
- `DEVICE` — `cpu` یا `cuda`
- `WHISPER_COMPUTE_TYPE` — CPU: `int8`/`int8_float16`، GPU: `float16`
- `CPU_THREADS` (پیش‌فرض 4), `NUM_WORKERS` (پیش‌فرض 1)
- `BEAM_SIZE` (پیش‌فرض 5), `BEST_OF` (پیش‌فرض 5)
- `VAD_MIN_SILENCE_MS` (پیش‌فرض 500), `VAD_SPEECH_PAD_MS` (پیش‌فرض 200)

کش مدل‌ها در `/root/.cache` نگه‌داری می‌شود. پیشنهاد می‌شود volume با نام `model-cache` استفاده شود.

### GPU (اختیاری)
- نصب NVIDIA Container Toolkit
```bash
docker run --rm -p 8000:8000 \
  --gpus all \
  -e DEVICE=cuda \
  -e WHISPER_COMPUTE_TYPE=float16 \
  -e WHISPER_MODEL=large-v3 \
  -v model-cache:/root/.cache \
  voice2text:latest
```

### نکات کیفیت برای فارسی
- مدل بزرگ‌تر (مانند `large-v3`) روی GPU کیفیت بسیار بهتری دارد
- گزینه «ورودی فارسی است» را فعال بگذارید یا `language=fa` ارسال کنید
- برای دقت بالاتر `BEAM_SIZE` و `BEST_OF` را 6–8 قرار دهید (کندتر می‌شود)
- کیفیت ورودی (نویز کمتر، نرخ نمونه بالاتر) تاثیر مستقیم دارد

---

## English

### Features
- Web UI for file upload and microphone recording
- Transcription with segments (timestamps)
- If input language is Persian (fa): translate to English using Whisper
- Otherwise: translate the final text to Persian (deep-translator)
- Option to force Persian input for better accuracy

### Quick Start with docker-compose
```bash
docker compose up -d --build
```
- UI: http://localhost:9000/ or http://localhost:9000/ui
- API docs: http://localhost:9000/docs
- Health: http://localhost:9000/health

### Run with Docker directly
```bash
docker build -t voice2text:latest .
docker run --rm -p 8000:8000 \
  -e WHISPER_MODEL=small \
  -e DEVICE=cpu \
  -e WHISPER_COMPUTE_TYPE=int8 \
  -v model-cache:/root/.cache \
  voice2text:latest
```
- UI: http://localhost:8000/

### API usage
- `POST /transcribe` — transcription only
  - Fields: `audio`, `language?`, `task?`, `initial_prompt?`, `vad_filter?`
- `POST /transcribe-both` — returns both transcription and translation
  - Fields: `audio`, `language?`, `initial_prompt?`, `vad_filter?`, `force_fa?`

Examples (compose on 9000):
```bash
curl -X POST "http://localhost:9000/transcribe" \
  -F "audio=@/path/to/audio.mp3"

curl -X POST "http://localhost:9000/transcribe-both" \
  -F "audio=@/path/to/audio.m4a" \
  -F "force_fa=true"
```

### Configuration
- `WHISPER_MODEL` (default `small`): `tiny|base|small|medium|large-v3`
- `DEVICE`: `cpu` or `cuda`
- `WHISPER_COMPUTE_TYPE`: CPU `int8`/`int8_float16`, GPU `float16`
- `CPU_THREADS`, `NUM_WORKERS`
- `BEAM_SIZE`, `BEST_OF`
- `VAD_MIN_SILENCE_MS`, `VAD_SPEECH_PAD_MS`

Models are cached at `/root/.cache`. Use a named volume (`model-cache`).

### Development
Requirements: Python 3.11, FFmpeg, internet access for deep-translator.
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
- UI: http://localhost:8000/ (when running locally)
- Project structure:
  - `app/core`: config, model provider
  - `app/services`: transcription service
  - `app/api/routes`: health, transcription, UI routes
  - `app/ui/templates`: web UI (Jinja2)
  - `app/utils`: async file IO

### Notes
- CORS is wide-open by default for convenience; restrict in production
- deep-translator uses online translation; without internet, Persian translation for non-fa inputs will be empty
- FFmpeg is required locally; the Docker image already includes it

Happy transcribing!
