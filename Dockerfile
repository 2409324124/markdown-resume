FROM python:3.13-slim

ENV LC_ALL=C.UTF-8 \
    LANG=C.UTF-8 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        fontconfig \
        fonts-dejavu \
        fonts-noto-cjk \
        libgdk-pixbuf-2.0-0 \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app
RUN ln -sf /app/bin/md2resume /usr/local/bin/md2resume
RUN mkdir -p /tmp/.cache/fontconfig && chmod -R 1777 /tmp/.cache

ENV HOME=/tmp \
    XDG_CACHE_HOME=/tmp/.cache

WORKDIR /resume
ENTRYPOINT ["md2resume"]
CMD ["--help"]
