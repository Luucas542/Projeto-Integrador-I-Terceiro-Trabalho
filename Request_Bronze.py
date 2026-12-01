from datetime import datetime, timezone
from pathlib import Path
import uuid
import requests
import pandas as pd

# Definição de caminhos e parâmetros
url = "https://dadosabertos.saude.gov.br/dataset/srag-2019-a-2026"
bronze_dir = Path("bronze/origem_api")
bronze_dir.mkdir(parents=True, exist_ok=True)

# Execução da requisição de ingestão
response = requests.get(url, timeout=30)
response.raise_for_status()

# Geração de metadados técnicos
timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
batch_id = str(uuid.uuid4())
nome_arquivo = f"dados_{timestamp}.parquet"
caminho_completo = bronze_dir / nome_arquivo

# Preparação do registro mantendo o dado original intacto
payload = {
    "_ingested_at": [datetime.now(timezone.utc)],
    "_source_file": [str(caminho_completo)],
    "_batch_id": [batch_id],
    "source_url": [url],
    "status_code": [response.status_code],
    "_raw_data": [response.text]
}

# Criação do DataFrame e salvamento em formato Parquet
df = pd.DataFrame(payload)
df.to_parquet(caminho_completo, index=False)

print(f"Ingestão concluída com sucesso!")
print(f"Lote: {batch_id}")
print(f"Salvo em: {caminho_completo}")