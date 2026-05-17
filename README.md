# Mini Motor de Busca Semântica - FGV IBRE

Solução em Python para o desafio técnico de estágio em Ciência de Dados do FGV IBRE. O projeto limpa notícias econômicas, gera embeddings com `sentence-transformers` e executa busca semântica por similaridade.

## Passo a Passo Executado

1. Analisei o `README.md` original e o arquivo `dados/noticias_brutas.json`.
2. Criei uma estrutura simples em Python para as três etapas do desafio.
3. Implementei a limpeza dos textos, usando BeautifulSoup para tratar HTML e regras textuais para remover metadados, timestamps, links e excesso de espaços.
4. Gerei o arquivo `dados/noticias_limpas.json`, que deve ser versionado junto com a solução.
5. Implementei a geração de embeddings com `sentence-transformers`.
6. Implementei a busca semântica com embeddings normalizados e produto interno, equivalente à similaridade.
7. Executei o pipeline completo em ambiente virtual `.venv`.
8. Validei qualitativamente as três consultas solicitadas no enunciado.

## Estrutura

```text
.
├── dados/
│   ├── noticias_brutas.json
│   └── noticias_limpas.json
├── src/
│   ├── cleaning.py
│   ├── config.py
│   ├── embeddings.py
│   └── search.py
├── run_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

Os embeddings são gerados em `artefatos/embeddings.npz` e os metadados em `artefatos/metadata.json`. A pasta `artefatos/` está no `.gitignore` porque esses arquivos são reproduzíveis e podem crescer em corpora maiores. O cache do Hugging Face fica em `.cache/huggingface`, também ignorado pelo git.

## Como Rodar

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Execute o pipeline completo:

```powershell
python run_pipeline.py
```

Também é possível rodar cada etapa separadamente:

```powershell
python -m src.cleaning
python -m src.embeddings
python -m src.search "inflação e preços ao consumidor" --top-k 5
```

## Etapa 1 - Limpeza

A limpeza combina parser HTML com normalizações textuais. As principais decisões foram:

- `BeautifulSoup` com parser `lxml` para extrair o texto visível de fragmentos HTML de forma mais robusta do que regex.
- `html.unescape` como reforço para converter entidades como `&agrave;`, `&ccedil;` e `&nbsp;`.
- Regras simples por prefixo para remover chamadas editoriais como `Publicado em`, `Leia o comunicado completo` e `Fonte:`.
- Expressões regulares curtas apenas para datas, URLs isoladas e normalização, não para interpretar HTML.
- Remoção de linhas de publicação, datas soltas, chamadas para links externos e fontes embutidas no corpo.
- Normalização de múltiplas quebras de linha, espaços duplicados e espaços antes de pontuação.
- Criação de dois campos textuais:
  - `texto_limpo`: corpo tratado da notícia.
  - `texto_busca`: título concatenado ao corpo, usado nos embeddings para dar mais peso ao assunto principal.

O caso extremo `"Nota curta"` foi preservado, pois demonstra que o pipeline lida com textos mínimos sem quebrar.

## Etapa 2 - Embeddings

Modelo escolhido: `paraphrase-multilingual-MiniLM-L12-v2`.

A escolha privilegia três pontos:

- Suporte multilíngue, adequado para textos e consultas em português.
- Bom custo-benefício para um corpus pequeno, com inferência rápida em CPU.
- Vetores semânticos robustos para tarefas de similaridade de sentenças e parágrafos.

Os embeddings são gerados com `normalize_embeddings=True`. Assim, a busca pode usar produto interno diretamente como similaridade de cosseno.

## Etapa 3 - Busca Semântica

A busca recebe uma consulta livre, gera o embedding da consulta com o mesmo modelo e ordena os documentos por similaridade com os vetores das notícias.

Exemplo:

```powershell
python -m src.search "mudanças na taxa de juros" --top-k 5
```

## Avaliação Qualitativa

O pipeline foi executado com as três consultas exigidas:

### "mudanças na taxa de juros"

Principais resultados:

1. `Copom mantém Selic em 13,75% ao ano pela quarta reunião consecutiva`
2. `Selic deve recuar a 9% até o fim de 2024, projetam economistas`
3. `Crédito total no Brasil atinge R$ 5,6 trilhões com desaceleração no crescimento`
4. `Copom inicia ciclo de corte e reduz Selic para 13,25%`

A consulta recupera corretamente textos sobre Selic, Copom, política monetária e juros. O artigo de crédito aparece porque menciona taxa média de juros e condições financeiras restritivas.

### "mercado de trabalho e desemprego"

Principais resultados:

1. `Desemprego juvenil no Brasil ainda preocupa apesar de melhora geral`
2. `Taxa de desemprego cai para 7,9% no segundo trimestre, menor nível desde 2014`
3. `Setor de serviços cresce 0,6% em junho e supera expectativas`

Os dois primeiros resultados são diretamente sobre desemprego. O terceiro é coerente como resultado secundário, pois relaciona serviços, consumo e melhora do mercado de trabalho.

### "inflação e preços ao consumidor"

Principais resultados:

1. `Inflação ao produtor (IPA) desacelera e pressão sobre preços finais diminui`
2. `IGP-M registra terceira deflação consecutiva em agosto`
3. `Selic deve recuar a 9% até o fim de 2024, projetam economistas`

Os resultados priorizam inflação, índices de preços, deflação e pressão sobre preços ao consumidor. A presença de Selic como resultado secundário é aceitável porque o texto associa queda da inflação ao ciclo de juros.

## Observações

Na primeira execução, o `sentence-transformers` baixa o modelo escolhido para o cache local do Hugging Face. Depois disso, as próximas execuções tendem a ser mais rápidas.