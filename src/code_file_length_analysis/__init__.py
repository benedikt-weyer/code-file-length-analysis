from __future__ import annotations

import argparse
from collections.abc import Iterable
from pathlib import Path


CODE_SUFFIXES = {
    ".c",
    ".cc",
    ".cpp",
    ".cs",
    ".css",
    ".go",
    ".h",
    ".hpp",
    ".html",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".kt",
    ".kts",
    ".lua",
    ".m",
    ".md",
    ".php",
    ".pl",
    ".py",
    ".rb",
    ".rs",
    ".scala",
    ".scss",
    ".sh",
    ".sql",
    ".swift",
    ".toml",
    ".ts",
    ".tsx",
    ".vue",
    ".xml",
    ".yaml",
    ".yml",
}

CODE_FILENAMES = {
    "CMakeLists.txt",
    "Dockerfile",
    "Jenkinsfile",
    "Makefile",
    "justfile",
}

IGNORED_DIRECTORIES = {"target"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rank code files in a directory by line count."
    )
    parser.add_argument("directory", type=Path, help="Directory to scan recursively.")
    parser.add_argument(
        "--min-lines",
        type=int,
        default=0,
        help="Only include files with at least this many lines.",
    )
    parser.add_argument(
        "--format",
        choices=("flat", "relative"),
        default="relative",
        help="Display only the file name or the full path relative to the scan root.",
    )
    return parser.parse_args()


def is_code_file(path: Path) -> bool:
    return path.name in CODE_FILENAMES or path.suffix.lower() in CODE_SUFFIXES


def count_lines(path: Path) -> int:
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        return sum(1 for _ in handle)


def is_ignored_path(path: Path) -> bool:
    return any(part in IGNORED_DIRECTORIES for part in path.parts)


def iter_ranked_files(root: Path, min_lines: int) -> Iterable[tuple[Path, int]]:
    files_with_lengths: list[tuple[Path, int]] = []

    for path in root.rglob("*"):
        if is_ignored_path(path):
            continue

        if not path.is_file() or not is_code_file(path):
            continue

        line_count = count_lines(path)
        if line_count < min_lines:
            continue

        files_with_lengths.append((path, line_count))

    return sorted(files_with_lengths, key=lambda entry: (-entry[1], str(entry[0])))


def render_path(path: Path, root: Path, output_format: str) -> str:
    if output_format == "flat":
        return path.name

    return str(path.relative_to(root))


def main() -> None:
    args = parse_args()
    root = args.directory.resolve()

    if args.min_lines < 0:
        raise SystemExit("--min-lines must be zero or greater")

    if not root.exists():
        raise SystemExit(f"Directory does not exist: {args.directory}")

    if not root.is_dir():
        raise SystemExit(f"Path is not a directory: {args.directory}")

    for path, line_count in iter_ranked_files(root, args.min_lines):
        print(f"{line_count:>8}  {render_path(path, root, args.format)}")
