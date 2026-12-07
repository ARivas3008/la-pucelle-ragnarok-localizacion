"""Preflight reproducible P30A. No certifica pruebas visuales."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

EXPECTED = "ecd0984416987c578b380d610b9c6d21cd4817854334fec015f0190232ce15ab"

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("--ppsspp", type=Path, required=True)
    parser.add_argument("--launch", action="store_true")
    args = parser.parse_args()
    result = {"expected_sha256": EXPECTED, "iso": str(args.iso),
              "actual_sha256": None, "identity_verified": False,
              "runtime_visual_verified": False}
    try:
        result["actual_sha256"] = sha256(args.iso)
    except OSError as exc:
        result["iso_error"] = str(exc)
    result["identity_verified"] = result["actual_sha256"] == EXPECTED
    try:
        version = subprocess.run([str(args.ppsspp.resolve()), "--version"],
                                 capture_output=True, text=True, timeout=15)
        result["ppsspp_version"] = version.stdout.strip()
        result["ppsspp_exit"] = version.returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        result["ppsspp_error"] = str(exc)
    ready = (result["identity_verified"] and result.get("ppsspp_exit") == 0
             and result.get("ppsspp_version") == "v1.20.4")
    result["ready"] = ready
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)
    if not ready:
        return 2
    if args.launch:
        return subprocess.call([str(args.ppsspp.resolve()), "--windowed",
                                str(args.iso.resolve())])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
