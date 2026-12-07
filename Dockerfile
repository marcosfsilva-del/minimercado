FROM python:3.14-slim AS builder

WORKDIR /app
COPY requirements-dev.txt requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install --prefix=/install -r requirements.txt

COPY . .
RUN python -m compileall -q app scripts tasks.py

FROM python:3.14-slim

RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db

COPY --from=builder /install /usr/local
COPY . .

# pip/setuptools nao sao necessarios em execucao (as dependencias ja foram instaladas no
# builder) e embutem bibliotecas (msgpack, urllib3...) com CVEs; remove da imagem final.
RUN (python -m pip uninstall -y pip setuptools wheel || true) \
    && rm -rf /usr/local/lib/python3.14/site-packages/pip* \
              /usr/local/lib/python3.14/site-packages/setuptools* \
              /usr/local/lib/python3.14/site-packages/pkg_resources \
              /usr/local/lib/python3.14/ensurepip/_bundled \
              /usr/local/bin/pip*

RUN mkdir -p data

EXPOSE 3000
CMD ["sh", "-c", "python tasks.py db-seed && python -m app.core.server"]
