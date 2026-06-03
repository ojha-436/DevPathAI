#!/usr/bin/env bash
# Deploy the DevPath AI dashboard (Streamlit + ADK agent) to Cloud Run.
#
# Prereqs (one time):
#   gcloud auth login
#   gcloud config set project YOUR_PROJECT_ID
#   gcloud services enable run.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com
#   # store secrets so they are NOT baked into the image:
#   printf "YOUR_GEMINI_KEY" | gcloud secrets create GOOGLE_API_KEY --data-file=-
#   printf "YOUR_ATLAS_URI"  | gcloud secrets create MONGODB_URI    --data-file=-
#
# Usage:  bash deploy/cloudrun_deploy.sh
set -euo pipefail

SERVICE="${SERVICE:-devpath-ai}"
REGION="${REGION:-us-central1}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-2.0-flash}"
EMBEDDING_MODEL="${EMBEDDING_MODEL:-text-embedding-004}"

# MCP over stdio is flaky on serverless cold starts. Keep it OFF for the hosted
# dashboard and demo MongoDB-as-MCP locally / on Agent Engine. Flip to true to try it.
ENABLE_MONGODB_MCP="${ENABLE_MONGODB_MCP:-false}"

echo "Deploying $SERVICE to $REGION ..."

gcloud run deploy "$SERVICE" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --min-instances 0 \
  --set-env-vars "GEMINI_MODEL=${GEMINI_MODEL},EMBEDDING_MODEL=${EMBEDDING_MODEL},EMBEDDING_DIMS=768,DB_NAME=devpath,VECTOR_INDEX=vector_index,ENABLE_MONGODB_MCP=${ENABLE_MONGODB_MCP},DEFAULT_USER=demo_student" \
  --set-secrets "GOOGLE_API_KEY=GOOGLE_API_KEY:latest,MONGODB_URI=MONGODB_URI:latest"

echo "Done. The service URL is printed above."
echo "NOTE: seed the DB once before/after deploy:  python -m db.seed_data && python -m db.vector_index"
