import argparse
import json
import os
from pathlib import Path

import numpy as np

from src.config import (
    ARTIFACTS_DIR,
    CLEAN_DATA_PATH,
    DEFAULT_MODEL_NAME,
    EMBEDDINGS_PATH,
    HF_CACHE_DIR,
    METADATA_PATH,
)


def load_clean_data(path=CLEAN_DATA_PATH):
    if not path.exists():
        raise FileNotFoundError(
            f"Arquivo de dados limpos não encontrado: {path}. "
            "Execute primeiro: python -m src.cleaning"
        )
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_sentence_transformer(model_name):
    os.environ.setdefault("HF_HOME", str(HF_CACHE_DIR))

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "A biblioteca sentence-transformers não está instalada. "
            "Instale as dependências com: python -m pip install -r requirements.txt"
        ) from exc

    return SentenceTransformer(model_name)


def build_embeddings(
    clean_data_path=CLEAN_DATA_PATH,
    embeddings_path=EMBEDDINGS_PATH,
    metadata_path=METADATA_PATH,
    model_name=DEFAULT_MODEL_NAME,
):
    records = load_clean_data(clean_data_path)

    texts = []
    for record in records:
        texts.append(record["texto_busca"])

    model = load_sentence_transformer(model_name)
    embeddings = model.encode(
        texts,
        batch_size=16,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    ).astype("float32")

    metadata = []
    for record in records:
        item = {
            "id": record["id"],
            "titulo": record["titulo"],
            "data": record["data"],
            "fonte": record["fonte"],
            "texto_limpo": record["texto_limpo"],
        }
        metadata.append(item)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(embeddings_path, embeddings=embeddings)
    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(
            {
                "model_name": model_name,
                "embedding_shape": list(embeddings.shape),
                "documents": metadata,
            },
            file,
            ensure_ascii=False,
            indent=2,
        )
        file.write("\n")

    return embeddings, metadata


def parse_args():
    parser = argparse.ArgumentParser(description="Gera embeddings para as notícias limpas.")
    parser.add_argument("--clean-data", type=Path, default=CLEAN_DATA_PATH)
    parser.add_argument("--embeddings", type=Path, default=EMBEDDINGS_PATH)
    parser.add_argument("--metadata", type=Path, default=METADATA_PATH)
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME)
    return parser.parse_args()


def main():
    args = parse_args()
    embeddings, metadata = build_embeddings(args.clean_data, args.embeddings, args.metadata, args.model)
    print(f"Embeddings salvos em {args.embeddings} com shape {embeddings.shape}.")
    print(f"Metadados salvos em {args.metadata} ({len(metadata)} documentos).")


if __name__ == "__main__":
    main()
