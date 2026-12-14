import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import prop_lib


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Export UPropBench tasks or run its self-test."
    )
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--export", type=Path, metavar="JSONL")
    action.add_argument("--selftest", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--per-family", type=positive_int, default=30)
    args = parser.parse_args(argv)

    if args.selftest:
        prop_lib._selftest()
        return

    tasks = prop_lib.make_tasks(seed=args.seed, per_family=args.per_family)
    content = "".join(
        json.dumps(task, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
        for task in tasks
    ).encode("utf-8")

    temporary = NamedTemporaryFile(dir=args.export.parent, delete=False)
    temp_path = Path(temporary.name)
    try:
        with temporary:
            temporary.write(content)
        temp_path.replace(args.export)
    finally:
        temp_path.unlink(missing_ok=True)

    print(f"Exported {len(tasks)} tasks to {args.export}")
    print(f"SHA-256: {hashlib.sha256(content).hexdigest()}")


if __name__ == "__main__":
    main()
