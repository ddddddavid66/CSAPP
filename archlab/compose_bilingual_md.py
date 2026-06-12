from __future__ import annotations

from pathlib import Path


ROOT = Path(r"C:\Users\123\Desktop\csapplab")
TARGETS = [
    "archlab",
    "attacklab",
    "bomblab",
    "cachelab",
    "datalab",
    "malloclab",
    "proxylab",
    "shlab",
]


def compose(name: str) -> None:
    folder = ROOT / name
    src = folder / f"{name}.md"
    zh = folder / f"{name}.zh.md"
    dst = folder / f"{name}.en-zh.md"

    english = src.read_text(encoding="utf-8").rstrip()
    chinese = zh.read_text(encoding="utf-8").rstrip()

    out = (
        english
        + "\n\n---\n\n"
        + "# 中文译文\n\n"
        + chinese
        + "\n"
    )
    dst.write_text(out, encoding="utf-8")


def main() -> None:
    for name in TARGETS:
        compose(name)
        print(f"composed {name}")


if __name__ == "__main__":
    main()
