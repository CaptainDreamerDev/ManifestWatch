"""Compare local files against a trusted JSON snapshot."""
import argparse
import hashlib
import json
from pathlib import Path

def snapshot(root):
    if not root.is_dir():
        raise ValueError("Expected a directory")
    result = {}
    for folder, dirs, names in root.walk(on_error=raise_error):
        for name in names:
            path = folder / name
            if path.is_symlink() or not path.is_file():
                continue
            with path.open("rb") as stream:
                result[path.relative_to(root).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result

def raise_error(error):
    raise error

def compare(before, after):
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            yield ("added" if name not in before else "removed" if name not in after else "modified", name)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["init", "check"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    if args.manifest.resolve().is_relative_to(args.folder.resolve()):
        parser.error("Keep the manifest outside the monitored folder")
    current = snapshot(args.folder)
    if args.action == "init":
        with args.manifest.open("x", encoding="utf8") as out:
            json.dump(current, out, indent=2, sort_keys=True)
        print("Recorded", len(current), "files")
    else:
        previous = json.loads(args.manifest.read_text(encoding="utf8"))
        changes = list(compare(previous, current))
        print(json.dumps(changes, indent=2))
        raise SystemExit(int(bool(changes)))
