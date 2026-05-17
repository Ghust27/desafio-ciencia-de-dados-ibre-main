import argparse
import html
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from src.config import CLEAN_DATA_PATH, RAW_DATA_PATH


MULTISPACE_RE = re.compile(r"[ \t\r\f\v]+")
MULTINEWLINE_RE = re.compile(r"\n{2,}")
DATE_LINE_RE = re.compile(r"^\d{1,2}/\d{1,2}/\d{4}\b")
URL_LINE_RE = re.compile(
    r"^(?:https?://)?(?:www\.)?[\w.-]+\.[a-z]{2,}(?:/[^\s]*)?\.?$",
    flags=re.IGNORECASE,
)
URL_TOKEN_RE = re.compile(r"\b(?:https?://)?(?:www\.)?[\w.-]+\.[a-z]{2,}(?:/[^\s.,;:!?]*)?\.?", flags=re.IGNORECASE)
NOISE_PREFIXES = (
    "publicado em",
    "leia o comunicado completo",
    "dados completos disponíveis",
    "acesse a pnad",
    "veja a cotação completa",
    "para acessar o relatório completo",
    "fonte:",
)


def _strip_html(raw_text):
    soup = BeautifulSoup(raw_text, "lxml")

    for tag in soup(["script", "style", "template"]):
        tag.decompose()

    return soup.get_text(separator="\n", strip=True)


def _normalize_text(text):
    text = html.unescape(html.unescape(text))
    text = text.replace("\xa0", " ")
    text = text.replace("–", "-").replace("—", "-")
    text = MULTISPACE_RE.sub(" ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"([(\[])\s+", r"\1", text)
    text = re.sub(r"\s+([)\]])", r"\1", text)
    text = re.sub(r" *\n *", "\n", text)
    text = MULTINEWLINE_RE.sub("\n", text)
    return text.strip()


def _is_noise_line(line):
    normalized = line.lower().strip()

    for prefix in NOISE_PREFIXES:
        if normalized.startswith(prefix):
            return True

    if DATE_LINE_RE.match(normalized):
        return True

    if URL_LINE_RE.match(normalized):
        return True

    return False


def _remove_noise_lines(text):
    kept_lines = []

    for line in text.splitlines():
        line = line.strip().strip("|").strip()
        if not line:
            continue
        if _is_noise_line(line):
            continue
        line = URL_TOKEN_RE.sub("", line).strip()
        if not line:
            continue
        kept_lines.append(line)

    return " ".join(kept_lines)


def clean_text(raw_text):
    """Remove HTML, entities, timestamps, metadata lines and excess spacing."""
    without_html = _strip_html(raw_text)
    normalized = _normalize_text(without_html)
    without_noise = _remove_noise_lines(normalized)
    return _normalize_text(without_noise)


def clean_record(record):
    clean_body = clean_text(record.get("texto", ""))
    title = _normalize_text(html.unescape(record.get("titulo", "")).strip())
    searchable_text = f"{title}. {clean_body}".strip()

    return {
        "id": record["id"],
        "titulo": title,
        "data": record["data"],
        "fonte": record["fonte"],
        "texto_limpo": clean_body,
        "texto_busca": searchable_text,
        "tamanho_texto_limpo": len(clean_body),
    }


def load_raw_data(input_path):
    with input_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_clean_data(records, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)
        file.write("\n")


def clean_dataset(input_path=RAW_DATA_PATH, output_path=CLEAN_DATA_PATH):
    raw_records = load_raw_data(input_path)

    clean_records = []
    for record in raw_records:
        clean_records.append(clean_record(record))

    write_clean_data(clean_records, output_path)
    return clean_records


def parse_args():
    parser = argparse.ArgumentParser(description="Limpa o corpus bruto de notícias econômicas.")
    parser.add_argument("--input", type=Path, default=RAW_DATA_PATH, help="Caminho para noticias_brutas.json")
    parser.add_argument("--output", type=Path, default=CLEAN_DATA_PATH, help="Caminho de saída do JSON limpo")
    return parser.parse_args()


def main():
    args = parse_args()
    records = clean_dataset(args.input, args.output)
    print(f"Arquivo limpo gerado em {args.output} ({len(records)} notícias).")


if __name__ == "__main__":
    main()
