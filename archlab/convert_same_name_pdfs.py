from __future__ import annotations

import argparse
from pathlib import Path

from convert_archlab_pdf_to_md import convert


def iter_targets(root: Path) -> list[tuple[Path, Path]]:
    targets: list[tuple[Path, Path]] = []
    for folder in sorted(path for path in root.iterdir() if path.is_dir()):
        pdf_path = folder / f"{folder.name}.pdf"
        md_path = folder / f"{folder.name}.md"
        if pdf_path.exists():
            targets.append((pdf_path, md_path))
    return targets


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert each folder's same-name PDF into a same-name Markdown file."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=r"C:\Users\123\Desktop\csapplab",
        help="Root directory containing lab folders",
    )
    args = parser.parse_args()

    root = Path(args.root)
    targets = iter_targets(root)

    for pdf_path, md_path in targets:
        convert(pdf_path, md_path)
        print(f"converted {pdf_path} -> {md_path}")


if __name__ == "__main__":
    main()
