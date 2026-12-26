"""Command line interface: build, audit or compare prompt specifications."""
import argparse
import difflib
import json
from pathlib import Path
import sys
from .core import load_spec, compile_prompt, audit_spec, SpecError


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m promptforge", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="Compile a JSON specification")
    build.add_argument("spec")
    build.add_argument("-o", "--output", help="Write the system prompt to a file")
    audit = sub.add_parser("audit", help="Show static completeness checks")
    audit.add_argument("spec")
    compare = sub.add_parser("compare", help="Show changes between two compiled prompts")
    compare.add_argument("before")
    compare.add_argument("after")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            result = compile_prompt(load_spec(args.spec))
            if args.output:
                Path(args.output).write_text(result, encoding="utf-8")
            else:
                print(result, end="")
        elif args.command == "audit":
            print(json.dumps(audit_spec(load_spec(args.spec)), indent=2))
        else:
            before = compile_prompt(load_spec(args.before))
            after = compile_prompt(load_spec(args.after))
            print("".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                               fromfile=args.before, tofile=args.after)), end="")
        return 0
    except (OSError, UnicodeError, SpecError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
