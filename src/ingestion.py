"""Validated JSON and CSV transcript ingestion."""
import csv,json
from datetime import datetime
from pathlib import Path
REQUIRED_FIELDS=("call_id","timestamp","agent_id","customer_id","transcript","verification_status")
VALID_VERIFICATION={"verified","unverified","unknown"}
class IngestionError(ValueError):
    """Input cannot be safely interpreted."""
def validate_timestamp(value):
    if not isinstance(value,str) or not value.strip(): raise IngestionError("timestamp must be a non-empty ISO-8601 string")
    try: datetime.fromisoformat(value.strip().replace("Z","+00:00"))
    except ValueError as exc: raise IngestionError(f"invalid ISO-8601 timestamp: {value!r}") from exc
    return value.strip()
def validate_record(record):
    if not isinstance(record,dict): raise IngestionError("each call record must be an object")
    missing=[key for key in REQUIRED_FIELDS if key not in record]
    if missing: raise IngestionError("missing mandatory fields: "+", ".join(missing))
    cleaned={}
    for key in REQUIRED_FIELDS:
        value=record[key]
        if value is None or not str(value).strip(): raise IngestionError(f"{key} cannot be empty")
        cleaned[key]=" ".join(str(value).split()) if key=="transcript" else str(value).strip()
    cleaned["timestamp"]=validate_timestamp(cleaned["timestamp"])
    cleaned["verification_status"]=cleaned["verification_status"].lower()
    if cleaned["verification_status"] not in VALID_VERIFICATION: raise IngestionError("verification_status must be verified, unverified, or unknown")
    return cleaned
def remove_duplicates(records):
    seen=set(); result=[]
    for record in records:
        if record["call_id"] not in seen: seen.add(record["call_id"]); result.append(record)
    return result
def load_json(path):
    source=Path(path)
    try: payload=json.loads(source.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise IngestionError(f"could not read JSON {source}: {exc}") from exc
    if not isinstance(payload,list): raise IngestionError("JSON input must contain a list")
    return remove_duplicates([validate_record(row) for row in payload])
def load_csv(path):
    source=Path(path)
    try:
        with source.open(encoding="utf-8-sig",newline="") as handle:
            reader=csv.DictReader(handle)
            if reader.fieldnames is None: raise IngestionError("CSV must include a header")
            missing=[key for key in REQUIRED_FIELDS if key not in reader.fieldnames]
            if missing: raise IngestionError("CSV missing columns: "+", ".join(missing))
            return remove_duplicates([validate_record(row) for row in reader])
    except OSError as exc: raise IngestionError(f"could not read CSV {source}: {exc}") from exc
def load_records(path):
    suffix=Path(path).suffix.lower()
    if suffix==".json": return load_json(path)
    if suffix==".csv": return load_csv(path)
    raise IngestionError("supported formats are .json and .csv")
