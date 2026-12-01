from datetime import datetime, timezone
from pathlib import Path
import json
import requests

url = "https://dadosabertos.saude.gov.br/dataset/srag-2019-a-2026"
bronze_dir = Path("bronze/origem_api")
bronze_dir.mkdir(parents=True, exist_ok=True)

response = requests.get(url, timeout=30)
response.raise_for_status()

timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
arquivo = bronze_dir / f"dados_{timestamp}.json"

payload = {
    "ingested_at": datetime.now(timezone.utc).isoformat(),
    "source_url": url,
    "status_code": response.status_code,
    "raw_data": response.text,
}

with arquivo.open("w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)