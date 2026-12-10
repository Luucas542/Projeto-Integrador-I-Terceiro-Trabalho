# Pipeline Medallion SRAG (2019–2026) — Do Dado Bruto ao Dashboard

**Projeto Integrador I · Engenharia de Computação (Unipampa)**

Pipeline reprodutível de Engenharia de Dados em Python seguindo a arquitetura **Medallion** (`Bronze → Silver → Gold`) para coleta, limpeza, agregação e visualização de registros públicos de Síndrome Respiratória Aguda Grave (SRAG / SIVEP-Gripe) do Portal de Dados Abertos do SUS.

## Estrutura do Repositório

- `Request_Bronze.py`: Coleta da página de catálogo do dataset oficial no Portal de Dados Abertos do SUS (`bronze/origem_api/`).
- `notebooks/02_silver.ipynb`: Extração dos arquivos Parquet oficiais (`INFLUDxx`), padronização de tipos, decodificação de categorias conforme dicionário do SUS, sinalização de inconsistências/duplicatas e geração de `data/silver/srag_silver.parquet`, `dicionario_silver.csv` e `registro_decisoes_silver.csv`.
- `notebooks/03_gold.ipynb`: Filtragem documentada de possíveis duplicatas idênticas e materialização das tabelas analíticas agregadas em `data/gold/` (`gold_kpis_gerais`, `gold_serie_temporal`, `gold_geografico`, `gold_demografico`, `gold_gravidade_desfecho` e `registro_decisoes_gold.csv`).
- `app.py`: Dashboard interativo em Streamlit que consome **exclusivamente** os artefatos da camada Gold.
- `requirements.txt`: Dependências Python do projeto.

## Como Executar

1. Crie e ative o ambiente virtual e instale as dependências:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   pip install -r requirements.txt