#!/usr/bin/env bash
# Deploy the DevPath orchestrator to Vertex AI Agent Engine via the ADK CLI.
#
# Prereqs (one time):
#   gcloud auth application-default login
#   gcloud config set project YOUR_PROJECT_ID
#   gcloud services enable aiplatform.googleapis.com storage.googleapis.com
#   gsutil mb -l us-central1 gs://YOUR_STAGING_BUCKET   # staging bucket for the deploy
#
# Usage:  PROJECT=my-proj BUCKET=my-bucket bash deploy/agent_engine_deploy.sh
set -euo pipefail

PROJECT="${PROJECT:?set PROJECT=your-gcp-project}"
REGION="${REGION:-us-central1}"
BUCKET="${BUCKET:?set BUCKET=your-staging-bucket (no gs:// prefix)}"

# ADK discovers `root_agent` from the agent package. Our agents/__init__.py re-exports it.
# If ADK can't find it, rename agents/orchestrator.py -> agents/agent.py (ADK's default).
adk deploy agent_engine \
  --project="$PROJECT" \
  --region="$REGION" \
  --staging_bucket="gs://${BUCKET}" \
  --display_name="DevPath AI" \
  agents

echo "Deployed. Manage it in the Vertex AI > Agent Engine console."
