import argparse
import json
from pathlib import Path

import numpy as np

from src.config import DEFAULT_MODEL_NAME, EMBEDDINGS_PATH, METADATA_PATH
from src.embeddings import load_sentence_transformer


def load_search_index(embeddings_path=EMBEDDINGS_PATH, metadata_path=METADATA_PATH):
    if not embeddings_path.exists() or not metadata_path.exists():
        raise FileNotFoundError(
            "Índice semântico não encontrado. Execute: python -m src.embeddings"
        )

    embeddings = np.load(embeddings_path)["embeddings"]
    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    return embeddings, metadata


def semantic_search(
    query,
    top_k=5,
    embeddings_path=EMBEDDINGS_PATH,
    metadata_path=METADATA_PATH,
    model_name=None,
):
    embeddings, metadata = load_search_index(embeddings_path, metadata_path)
    selected_model = model_name or metadata.get("model_name", DEFAULT_MODEL_NAME)
    model = load_sentence_transformer(selected_model)

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).astype("float32")[0]

    scores = embeddings @ query_embedding
    top_indices = np.argsort(scores)[::-1][:top_k]
    documents = metadata["documents"]

    results = []
    for index in top_indices:
        result = {
            "score": float(scores[index]),
            "id": documents[index]["id"],
            "titulo": documents[index]["titulo"],
            "data": documents[index]["data"],
            "fonte": documents[index]["fonte"],
            "trecho": documents[index]["texto_limpo"][:260],
        }
        results.append(result)

    return results


def print_results(query, results):
    print(f"\nConsulta: {query}")
    for rank, result in enumerate(results, start=1):
        print(
            f"{rank}. [{result['score']:.3f}] "
            f"{result['id']} - {result['titulo']} "
            f"({result['fonte']}, {result['data']})"
        )
        print(f"   {result['trecho']}...")


def parse_args():
    parser = argparse.ArgumentParser(description="Busca semântica em notícias econômicas.")
    parser.add_argument("query", nargs="*", help="Consulta em texto livre")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--embeddings", type=Path, default=EMBEDDINGS_PATH)
    parser.add_argument("--metadata", type=Path, default=METADATA_PATH)
    parser.add_argument("--model", default=None)
    return parser.parse_args()


def main():
    args = parse_args()
    query = " ".join(args.query).strip()
    if not query:
        raise SystemExit("Informe uma consulta. Exemplo: python -m src.search inflação e preços")

    results = semantic_search(query, args.top_k, args.embeddings, args.metadata, args.model)
    print_results(query, results)


if __name__ == "__main__":
    main()
