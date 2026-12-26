FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH=/opt/venv/bin:$PATH

# ffmpeg (libass + libx264), Montserrat ExtraBold (ä ö ü ß Ä Ö Ü) und Python 3.12
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl ffmpeg fontconfig fonts-montserrat \
      python3 python3-venv tzdata \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /app/fonts /data /models /music \
 && cp /usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf /app/fonts/ \
 && python3 -m venv /opt/venv

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app.py .

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8000/health || exit 1

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
