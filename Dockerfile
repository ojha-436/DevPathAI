# DevPath AI — container for Cloud Run (hosts the Streamlit dashboard + ADK agent).
FROM python:3.12-slim

WORKDIR /app

# NOTE: Cloud Run hosts the dashboard with ENABLE_MONGODB_MCP=false (stdio MCP is
# unreliable on serverless), so we keep the image Python-only for a fast, robust build.
# The MongoDB-MCP path is demoed locally (Node present) — see DEPLOY.md.

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Cloud Run injects $PORT (default 8080). Streamlit must bind 0.0.0.0:$PORT.
ENV PORT=8080
EXPOSE 8080

CMD streamlit run app.py \
    --server.port=${PORT} \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --server.enableCORS=false \
    --server.enableXsrfProtection=false
