from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "dados" / "noticias_brutas.json"
CLEAN_DATA_PATH = PROJECT_ROOT / "dados" / "noticias_limpas.json"
ARTIFACTS_DIR = PROJECT_ROOT / "artefatos"
EMBEDDINGS_PATH = ARTIFACTS_DIR / "embeddings.npz"
METADATA_PATH = ARTIFACTS_DIR / "metadata.json"
HF_CACHE_DIR = PROJECT_ROOT / ".cache" / "huggingface"

DEFAULT_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
DEFAULT_QUERIES = [
    "mudanças na taxa de juros",
    "mercado de trabalho e desemprego",
    "inflação e preços ao consumidor",
]
