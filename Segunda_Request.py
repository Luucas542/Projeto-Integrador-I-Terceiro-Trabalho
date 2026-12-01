from datetime import datetime, timezone
from pathlib import Path
import requests
import pandas as pd


url = "https://dadosabertos.saude.gov.br/dataset/srag-2019-a-2026"
bronze_dir = Path("bronze/origem_api")
bronze_dir.mkdir(parents=True, exist_ok=True)

response = requests.get(url, timeout=30)
response.raise_for_status()

timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
arquivo_parquet = bronze_dir / f"dados_{timestamp}.parquet"

# Check content type to decide how to parse the body
content_type = response.headers.get("Content-Type", "")
is_json = "application/json" in content_type

try:
    raw_data = response.json() if is_json else response.text
except Exception:
    raw_data = response.text

if isinstance(raw_data, dict):
    import json
    raw_data_str = json.dumps(raw_data, ensure_ascii=False)
else:
    raw_data_str = str(raw_data)

payload = {
    "ingested_at": [datetime.now(timezone.utc).isoformat()],
    "source_url": [url],
    "status_code": [response.status_code],
    "raw_data": [raw_data_str],
}

df = pd.DataFrame(payload)
df.to_parquet(arquivo_parquet, index=False, engine="pyarrow")

print(f"Arquivo salvo com sucesso em: {arquivo_parquet}")