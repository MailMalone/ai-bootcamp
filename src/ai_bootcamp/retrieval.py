import json
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / '.retrieval' / 'qdrant'
MODEL = 'intfloat/multilingual-e5-small'


@lru_cache(maxsize=1)
def encoder() -> SentenceTransformer:
    return SentenceTransformer(MODEL, device='cpu')


def vectors(texts: list[str], *, query: bool = False):
    prefix = 'query: ' if query else 'passage: '
    return encoder().encode(
        [prefix + text for text in texts], normalize_embeddings=True,
        batch_size=16, show_progress_bar=False,
    )


def store(collection: str, records: list[dict]) -> None:
    if not records or len({row['id'] for row in records}) != len(records):
        raise ValueError('Index needs nonempty records with unique IDs')
    encoded = vectors([row['text'] for row in records])
    # Stage a complete collection before switching the alias used by readers.
    staging = collection + '_' + str(uuid4())
    with closing(QdrantClient(path=str(STORE))) as client:
        if client.collection_exists(staging):
            client.delete_collection(staging)
        client.create_collection(staging, vectors_config=models.VectorParams(size=len(encoded[0]), distance=models.Distance.COSINE))
        client.upsert(staging, points=[
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, row['id'])), vector=vector.tolist(),
                payload={**row, 'embedding_model': MODEL},
            ) for row, vector in zip(records, encoded)
        ], wait=True)
        old = [alias for alias in client.get_aliases().aliases if alias.alias_name == collection]
        operations = [models.DeleteAliasOperation(delete_alias=models.DeleteAlias(alias_name=collection))] if old else []
        operations.append(models.CreateAliasOperation(create_alias=models.CreateAlias(collection_name=staging, alias_name=collection)))
        client.update_collection_aliases(operations)
        for alias in old:
            if alias.collection_name != staging:
                client.delete_collection(alias.collection_name)


def search(collection: str, query: str, limit: int = 3) -> list[dict]:
    vector = vectors([query], query=True)[0].tolist()
    with closing(QdrantClient(path=str(STORE))) as client:
        points = client.query_points(collection, query=vector, limit=limit, with_payload=True).points
    if any(point.payload['embedding_model'] != MODEL for point in points):
        raise ValueError('Stored embeddings use a different model. Rebuild the index.')
    return [{**point.payload, 'score': point.score} for point in points]


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))
