"""Download original IBM fixtures to a local copy for permitted learning use."""
from pathlib import Path
from urllib.request import urlopen
import argparse, hashlib, json
P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--verify-only",action="store_true")
parser.add_argument("--data-dir",type=Path,default=P/"data")
a=parser.parse_args()
a.data_dir.mkdir(parents=True,exist_ok=True)
manifest=json.loads((P/"data"/"ibm_sources.json").read_text())
for name,entry in manifest.items():
    p=a.data_dir/name
    if not a.verify_only and not p.exists():
        with urlopen(entry["url"],timeout=60) as response:
            data=response.read()
        if hashlib.sha256(data).hexdigest()!=entry["sha256"]:
            raise RuntimeError(f"Source snapshot differs: {name}. Review the source; no file written.")
        p.write_bytes(data)
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=entry["sha256"]:
        raise RuntimeError(f"Missing or changed fixture: {name}")
    print(f"Verified {name}")
