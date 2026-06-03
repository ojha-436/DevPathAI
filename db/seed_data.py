"""Embed the sample corpus and load it into MongoDB.

To fit the Atlas M0 free-tier search-index cap, ALL corpus types live in ONE
`corpus` collection, tagged with a `category` field, behind a single vector index.

Run:  python -m db.seed_data
Then create the index:  python -m db.vector_index
"""
from db.mongo_client import get_db
from db.sample_data import SEED
from tools.embeddings import embed_document

# SEED key (plural collection) -> singular category tag
CATEGORY = {
    "opportunities": "opportunity",
    "jobs": "job",
    "trends": "trend",
    "programs": "program",
}


def seed():
    db = get_db()

    # Drop the old per-type collections (frees their M0 search-index quota) + reset corpus.
    for old in ["opportunities", "jobs", "trends", "programs"]:
        db[old].drop()
    db.corpus.delete_many({})

    docs = []
    for coll, records in SEED.items():
        category = CATEGORY[coll]
        for r in records:
            doc = dict(r)
            doc["category"] = category
            doc["embedding"] = embed_document(r["text"])
            docs.append(doc)

    if docs:
        db.corpus.insert_many(docs)
    counts = {c: db.corpus.count_documents({"category": c}) for c in CATEGORY.values()}
    print(f"[ok] seeded {len(docs)} docs into 'corpus' -> {counts}")
    print("\nDone. Next: python -m db.vector_index")


if __name__ == "__main__":
    seed()
