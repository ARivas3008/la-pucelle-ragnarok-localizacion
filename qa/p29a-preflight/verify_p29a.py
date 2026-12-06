"""Read-only P29A identity gate. A PASS is not runtime approval."""
import argparse
import hashlib
import json
from pathlib import Path

def verify(path, expected_size, expected_sha256):
    try:
        h = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                size += len(chunk)
                h.update(chunk)
        digest = h.hexdigest()
        return {"size": size, "sha256": digest,
                "status": "PASS" if (size, digest) == (expected_size, expected_sha256) else "FAIL"}
    except OSError as exc:
        return {"status": "BLOCKED", "error": str(exc)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, required=True)
    parser.add_argument("--dlc", type=Path, required=True)
    parser.add_argument("--candidate-iso", type=Path)
    parser.add_argument("--candidate-dlc", type=Path)
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("manifest_p29a.json").read_text(encoding="utf-8"))
    result = {"version": "P29A", "source": {}, "candidate": {}, "runtime": "NOT_TESTED"}
    for name, ns, hs, nt, ht in manifest["artifacts"]:
        original = args.iso if name == "ISO" else args.dlc / name
        target = args.candidate_iso if name == "ISO" else (args.candidate_dlc / name if args.candidate_dlc else None)
        result["source"][name] = verify(original, ns, hs)
        result["candidate"][name] = verify(target, nt, ht) if target else {"status": "BLOCKED", "error": "candidate not supplied"}
    result["identity_gate"] = "PASS" if all(
        v["status"] == "PASS" for group in ("source", "candidate") for v in result[group].values()
    ) else "NOT_PASSED"
    print(json.dumps(result, indent=2))
    return 0 if result["identity_gate"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
