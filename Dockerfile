FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# 使用腾讯云 PyPI 镜像加速
RUN pip install --no-cache-dir -i https://mirrors.cloud.tencent.com/pypi/simple pip==24.2 setuptools==70.0.0 wheel==0.43.0

COPY requirements.txt /app/
RUN pip install --no-cache-dir -i https://mirrors.cloud.tencent.com/pypi/simple -r requirements.txt

COPY . /app

# CloudBase Run 会注入 PORT 环境变量，默认 8080
ENV PORT=8080

EXPOSE 8080

# 使用 gunicorn 启动 Flask 应用（app.py 内的 app 对象）
CMD ["sh", "-c", "gunicorn -w ${GUNICORN_WORKERS:-2} -k gthread -t 120 -b 0.0.0.0:${PORT:-8080} app:app"]