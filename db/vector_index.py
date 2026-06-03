"""Create a single Atlas Vector Search index on the `corpus` collection.

One vector index (with a `category` filter field) covers all corpus types, which
keeps us within the Atlas M0 free-tier search-index cap.

Run once after seeding:  python -m db.vector_index
Requires a MongoDB Atlas cluster (Vector Search is not available on local mongod).
"""
from pymongo.operations import SearchIndexModel

import config
from db.mongo_client import get_db


def create_indexes():
    db = get_db()
    model = SearchIndexModel(
        definition={
            "fields": [
                {
                    "type": "vector",
                    "path": "embedding",
                    "numDimensions": config.EMBEDDING_DIMS,
                    "similarity": "cosine",
                },
                {"type": "filter", "path": "category"},
            ]
        },
        name=config.VECTOR_INDEX,
        type="vectorSearch",
    )
    try:
        db.corpus.create_search_index(model=model)
        print(f"[ok] requested vector index '{config.VECTOR_INDEX}' on 'corpus'")
    except Exception as e:
        print(f"[skip] corpus: {e}")
    print("\nIndex builds asynchronously on Atlas — give it ~1 minute before querying.")


if __name__ == "__main__":
    create_indexes()
