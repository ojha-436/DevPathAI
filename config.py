"""Central config. All modules import from here."""
import os
from dotenv import load_dotenv

load_dotenv()

# Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# Key used ONLY for embeddings (AI Studio). On Agent Engine we pass it as GEMINI_EMBED_KEY
# and deliberately DO NOT set GOOGLE_API_KEY there, so the agent + managed session service
# run on Vertex AI (this project) instead of the API key's project.
EMBED_API_KEY = os.getenv("GEMINI_EMBED_KEY") or GOOGLE_API_KEY
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-004")
EMBEDDING_DIMS = int(os.getenv("EMBEDDING_DIMS", "768"))

# MongoDB
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "devpath")
VECTOR_INDEX = os.getenv("VECTOR_INDEX", "vector_index")

# MongoDB-as-MCP (official mongodb-mcp-server via ADK MCPToolset)
ENABLE_MONGODB_MCP = os.getenv("ENABLE_MONGODB_MCP", "false").lower() in ("1", "true", "yes")

# App
DEFAULT_USER = os.getenv("DEFAULT_USER", "demo_student")
FIELD_FOCUS = "Computer Science / Artificial Intelligence"

# The collections that hold embedded corpora + the profile store.
COLLECTIONS = ["opportunities", "jobs", "trends", "programs", "profiles"]
