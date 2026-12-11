# Pipeline Medallion SRAG (2019–2026) — Do Dado Bruto ao Dashboard

**Projeto Integrador I · Engenharia de Computação (Unipampa) · Projeto 3**

Pipeline reprodutível de Engenharia de Dados em Python seguindo a arquitetura **Medallion** (`Bronze → Silver → Gold`) para coleta, limpeza, agregação e visualização de registros públicos de Síndrome Respiratória Aguda Grave (SRAG / SIVEP-Gripe) do Portal de Dados Abertos do SUS.

**Fonte oficial:** [Banco de dados da Síndrome Respiratória Aguda Grave (SRAG) – 2019 a 2026](https://dadosabertos.saude.gov.br/dataset/srag-2019-a-2026), Ministério da Saúde.

## Arquitetura

```
Portal de Dados Abertos do SUS
        │  requests
        ▼
BRONZE  notebooks/01_bronze.ipynb  → bronze/origem_api/        (página do dataset, sem transformação)
        │
        ▼
SILVER  notebooks/02_silver.ipynb  → bronze/registros_srag/    (arquivos INFLUDxx originais)
                                   → data/silver/              (registros limpos e padronizados)
        │
        ▼
GOLD    notebooks/03_gold.ipynb    → data/gold/                (tabelas agregadas)
        │
        ▼
DASHBOARD  app.py (Streamlit)      ← lê exclusivamente data/gold/
```

## Estrutura do repositório

```
├── notebooks/
│   ├── 01_bronze.ipynb      # coleta da página do dataset no portal do SUS
│   ├── 02_silver.ipynb      # localização e download dos INFLUDxx + limpeza e padronização
│   └── 03_gold.ipynb        # exclusão de duplicatas e tabelas agregadas
├── app.py                   # dashboard Streamlit (consome somente a Gold)
├── Request_Bronze.py        # mesma coleta do 01_bronze.ipynb, em script
├── Primeira_Request.py      # versão inicial da coleta (histórico, salva em JSON)
├── Segunda_Request.py       # segunda versão da coleta (histórico)
├── requirements.txt
├── .gitignore
└── README.md
```

As pastas de dados (`bronze/` e `data/`) são **geradas ao executar o pipeline** e não são versionadas, porque os arquivos do SUS têm centenas de MB e o GitHub limita arquivos a 100 MB. Qualquer pessoa recria todas elas seguindo os passos abaixo.

## Como executar

**Pré-requisitos:** Python 3.10 ou superior e conexão com a internet (o primeiro download do arquivo de 2026 leva alguns minutos).

1. **Crie e ative o ambiente virtual e instale as dependências**, na raiz do repositório:
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

2. **Execute os notebooks em ordem.** No VS Code ou no Jupyter, selecione o kernel do `.venv` e use *Restart & Run All* em cada um:
   1. `notebooks/01_bronze.ipynb`
   2. `notebooks/02_silver.ipynb`
   3. `notebooks/03_gold.ipynb`

   Cada notebook termina com validações (`assert`). Se algo estiver errado, a execução para ali e o erro não passa para a etapa seguinte.

3. **Abra o dashboard**, na raiz do repositório:
   ```bash
   streamlit run app.py
   ```
   O navegador abre em `http://localhost:8501`.

## Saídas de cada etapa

| Etapa | Pasta | Arquivos |
|---|---|---|
| Bronze | `bronze/origem_api/` | `dados_<AAAAMMDDTHHMMSSZ>.parquet`: página do dataset com metadados de coleta (`_ingested_at`, `_batch_id`, `source_url`, `status_code`, `_raw_data`) |
| Bronze (registros) | `bronze/registros_srag/` | `INFLUDxx-<data>.parquet`: arquivos oficiais do SIVEP-Gripe, sem alteração |
| Silver | `data/silver/` | `srag_silver.parquet`, `dicionario_silver.csv`, `registro_decisoes_silver.csv`, `catalogo_recursos_srag.parquet` |
| Gold | `data/gold/` | `gold_kpis_gerais`, `gold_serie_temporal`, `gold_geografico`, `gold_demografico`, `gold_gravidade_desfecho` (em `.parquet` e `.csv`) e `registro_decisoes_gold.csv` |

## Principais decisões

**Bronze**
- A coleta guarda a resposta do portal exatamente como chega, com metadados de rastreabilidade. Cada execução gera um arquivo novo, com data e hora no nome.

**Silver**
- Os links dos arquivos `INFLUDxx` são extraídos do catálogo em JSON (`__NEXT_DATA__`) da página guardada na Bronze. O formato **Parquet** foi escolhido por ser menor, tipado e permitir ler só as colunas necessárias.
- São lidas 24 das cerca de 190 colunas: datas e semanas epidemiológicas, UF e município, sexo, idade, raça/cor, internação, UTI, suporte ventilatório, classificação final e evolução.
- Os tipos são padronizados (datas, inteiros anuláveis `Int64`, códigos IBGE como texto) e os códigos são traduzidos conforme o Dicionário de Dados SRAG.
- "Ignorado" (código 9), "Não informado" (campo vazio) e "Código inválido" são mantidos como categorias separadas.
- A idade é convertida para anos com `NU_IDADE_N` + `TP_IDADE` (dias, meses ou anos) e agrupada em faixas etárias.
- **Nenhum registro é apagado.** Inconsistências e linhas idênticas são apenas marcadas (`flag_*` e `possivel_duplicata`).

**Gold**
- As linhas marcadas como `possivel_duplicata` são excluídas das contagens, e a quantidade excluída é registrada.
- Cada tabela agregada é validada: a soma de registros precisa ser igual ao total de registros válidos.

Cada decisão, com o número de linhas afetadas, fica registrada em `registro_decisoes_silver.csv` e `registro_decisoes_gold.csv`.

## Cuidados de interpretação

- Os valores são **contagens de registros notificados** no SIVEP-Gripe, e **não** taxas de incidência ou risco, que exigiriam população de referência e método epidemiológico próprio.
- O banco do ano corrente é **"vivo"**: o Ministério da Saúde o atualiza semanalmente, e casos recentes ainda podem mudar de classificação ou evolução.
- As bases são anonimizadas pelo Ministério da Saúde, conforme a LGPD (Lei 13.709/2018).
