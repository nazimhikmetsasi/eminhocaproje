import argparse
import json
import sys
from pathlib import Path

from kodkalitesi.compare import compare_scans
from kodkalitesi.priority import priorities, write_priority
from kodkalitesi.report import load_scan, write_comparison, write_scan
from kodkalitesi.scan import scan_path


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise ValueError(message)


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description="Python kodu için fonksiyon düzeyinde kalite ölçümü.")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="Python dosyasını veya klasörünü tara.")
    scan.add_argument("source", type=Path)
    scan.add_argument("--out", type=Path, required=True, help="Tarama raporu klasörü")
    compare = commands.add_parser(
        "compare", help="İki tarama JSON dosyasını karşılaştır."
    )
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    compare.add_argument(
        "--out", type=Path, required=True, help="Karşılaştırma raporu klasörü"
    )

    priority = commands.add_parser(
        "prioritize", help="Tarama ve dal kapsamından test önceliği çıkar."
    )
    priority.add_argument("scan", type=Path)
    priority.add_argument("coverage", type=Path)
    priority.add_argument(
        "--prefix", default="", help="Kapsam JSON'unda tarama kökünün yolu"
    )
    priority.add_argument("--out", required=True, type=Path)

    try:
        args = parser.parse_args(argv)
        if args.command == "prioritize":
            scan_result = load_scan(args.scan)
            coverage = json.loads(args.coverage.read_text(encoding="utf-8"))
            rows = priorities(scan_result.functions, coverage, args.prefix)
            write_priority(rows, args.out)
            print(f"Rapor: {args.out / 'priority.html'}")
            return (
                2
                if scan_result.issues
                or any(row["missing_branches"] is None for row in rows)
                else 0
            )
        if args.command == "scan":
            result = scan_path(args.source)
            write_scan(result, args.out)
            print(
                f"{len(result.functions)} fonksiyon ölçüldü. Rapor: {args.out / 'scan.html'}"
            )
            return 2 if result.issues else 0
        before = load_scan(args.before)
        after = load_scan(args.after)
        comparison = compare_scans(before, after)
        write_comparison(comparison, args.out)
        print(
            f"{len(comparison.changes)} fonksiyon kaydı. Rapor: {args.out / 'comparison.html'}"
        )
        return 2 if before.issues or after.issues else 0
    except (OSError, ValueError, TypeError) as error:
        print(f"Hata: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    # Legacy Windows pipes can use a code page that omits Turkish letters.
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())
