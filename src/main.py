"""Command-line entry point for VoiceGuard."""
import argparse,json
from pathlib import Path
from src.ingestion import load_records
from src.pipeline import audit_calls
from src.reporting import summarize,write_reports
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description="Audit synthetic voice-agent transcripts")
    parser.add_argument("--input",default=str(ROOT/"data"/"sample_calls.json"))
    parser.add_argument("--output",default=str(ROOT/"reports"))
    parser.add_argument("--training-data",default=str(ROOT/"data"/"training_data.csv"))
    args=parser.parse_args(); records=load_records(args.input)
    if not records: print("No calls found."); return 0
    results=audit_calls(records,training_path=args.training_data); paths=write_reports(results,args.output)
    print("VOICEGUARD — AI VOICE AGENT SAFETY AUDIT")
    print(json.dumps(summarize(results),indent=2))
    print("\nReports:"); [print(f"  {k}: {v}") for k,v in paths.items()]
    return 0
if __name__=="__main__": raise SystemExit(main())
