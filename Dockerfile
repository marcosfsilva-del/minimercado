# Imagens Chainguard (Wolfi): mínimas e reconstruídas diariamente, sem CVEs
# conhecidos. Substituem python:3.12-slim (Debian), que trazia dezenas de
# vulnerabilidades HIGH/CRITICAL de pacotes do sistema apontadas pelo Trivy.
# As tags latest/latest-dev saem juntas, com a mesma versão do Python.

# --- builder: tem shell e pip; monta o venv e compila o código ---
FROM cgr.dev/chainguard/python:latest-dev AS builder

USER root
WORKDIR /app

COPY requirements.txt ./
# pip não é usado em runtime: removê-lo do venv tira as CVEs dele da imagem final
RUN python -m venv /app/venv \
    && /app/venv/bin/python -m pip install --no-cache-dir -r requirements.txt \
    && /app/venv/bin/python -m pip uninstall -y pip

COPY . .
RUN mkdir -p data \
    && /app/venv/bin/python -m compileall -q app scripts tasks.py

# --- runtime: sem shell, sem gerenciador de pacotes, sem pip, usuário não-root ---
FROM cgr.dev/chainguard/python:latest

WORKDIR /app
ENV PORT=3000
ENV DATABASE_URL=sqlite:///data/devops_market.db
ENV PATH="/app/venv/bin:$PATH"

# 65532 = usuário nonroot da imagem; precisa escrever o SQLite em /app/data
COPY --from=builder --chown=65532:65532 /app /app

EXPOSE 3000
# Sem shell na imagem: o seed e o servidor rodam em sequência num só processo Python.
ENTRYPOINT ["/app/venv/bin/python", "-c", "import runpy; runpy.run_module('scripts.seed_database', run_name='__main__'); runpy.run_module('app.core.server', run_name='__main__')"]
