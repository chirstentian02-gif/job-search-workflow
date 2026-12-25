"""Load settings. Your own files in private/ win over the public examples."""
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / "private"
JOBS = PRIVATE / "jobs"
OUT = PRIVATE / "out"
NAMES = ("profile", "criteria", "sources")


class Loader(yaml.SafeLoader):
    """Safe YAML where only true/false are booleans, so ON (Ontario) and NO (Norway) stay text."""


Loader.yaml_implicit_resolvers = {
    first: [(tag, rule) for tag, rule in rules if tag != "tag:yaml.org,2002:bool" or first in "tTfF"]
    for first, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def read_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.load(f, Loader) or {}  # Loader extends SafeLoader


def load(name, demo=False):
    own = PRIVATE / f"{name}.yaml"
    if own.exists() and not demo:
        return read_yaml(own)
    example = ROOT / "config" / f"{name}.example.yaml"
    if not example.exists():
        raise SystemExit(f"private/{name}.yaml not found")
    if not demo:
        print(f"note: private/{name}.yaml not found, using the fictional example")
    return read_yaml(example)


def load_job(ref):
    """Accept a path, or the short name of a file in private/jobs."""
    for path in (Path(ref), JOBS / f"{ref}.yaml"):
        if path.is_file():
            job = read_yaml(path)
            job["_slug"] = path.stem
            return job
    raise SystemExit(f"job file not found: {ref}")


def init():
    JOBS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        target = PRIVATE / f"{name}.yaml"
        if target.exists():
            print(f"kept     private/{name}.yaml")
        else:
            shutil.copy(ROOT / "config" / f"{name}.example.yaml", target)
            print(f"created  private/{name}.yaml")
    deny = PRIVATE / "denylist.txt"
    if not deny.exists():
        deny.write_text("# One private word or phrase per line: your name, street, school, employers...\n"
                        "# `scan` fails if any of them appears in a public file.\n", encoding="utf-8")
        print("created  private/denylist.txt")
    print("Next: replace the sample data in private/ with your own. Git ignores that folder.")
