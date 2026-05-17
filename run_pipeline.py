from src.cleaning import clean_dataset
from src.config import DEFAULT_QUERIES
from src.embeddings import build_embeddings
from src.search import print_results, semantic_search


def main():
    clean_records = clean_dataset()
    print(f"Etapa 1 concluída: {len(clean_records)} notícias limpas.")

    build_embeddings()
    print("Etapa 2 concluída: embeddings gerados.")

    print("Etapa 3: validação das consultas sugeridas.")
    for query in DEFAULT_QUERIES:
        print_results(query, semantic_search(query, top_k=5))


if __name__ == "__main__":
    main()
