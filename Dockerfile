FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000 BIND_HOST=0.0.0.0
RUN useradd --system --uid 10001 appuser
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt
COPY wsgi_app.py server.py billing.py research_ai.py index.html workspace_storage.js manifest.webmanifest icon.svg robots.txt /app/
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import os,urllib.request,urllib.parse; h=urllib.parse.urlsplit(os.environ.get('PUBLIC_ORIGIN','http://localhost:8000')).netloc; urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8000/health',headers={'Host':h}),timeout=3).read()"
CMD ["gunicorn","--no-control-socket","--bind","0.0.0.0:8000","--workers","1","--worker-class","gthread","--threads","8","--timeout","90","--worker-tmp-dir","/dev/shm","--limit-request-line","4094","--limit-request-fields","50","--limit-request-field_size","8190","wsgi_app:application"]
