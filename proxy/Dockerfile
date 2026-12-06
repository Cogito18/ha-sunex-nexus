FROM python:3.12-alpine

LABEL org.opencontainers.image.title="sunex-nexus-proxy" \
      org.opencontainers.image.description="Transparent EW11 proxy + local Modbus TCP + HTTP JSON API for Sunex Nexus Split EVI 14 (SPRSUN Carel)" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app
RUN adduser -D -H -u 10001 appuser
COPY sprsun_proxy.py /app/sprsun_proxy.py
USER appuser

EXPOSE 1886 5020 8186

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python3 -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"HTTP_PORT\", \"8186\")}/state', timeout=3)" || exit 1

ENTRYPOINT ["python3", "-u", "/app/sprsun_proxy.py"]
