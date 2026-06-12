from __future__ import annotations

import argparse
import re
from pathlib import Path

import fitz


REPLACEMENTS = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\u02c6": "^",
    "\u2212": "-",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\xa0": " ",
}

ASM_HINTS = (
    ".align",
    ".quad",
    "%rax",
    "%rdi",
    "%rsi",
    "%rdx",
    "irmovq",
    "mrmovq",
    "rmmovq",
    "xorq",
    "src:",
    "dest:",
    "ele1:",
    "ncopy:",
)

C_HINTS = (
    "typedef",
    "struct ",
    "long ",
    "word_t",
    "return ",
    "while (",
    "if (",
    "else {",
    "/*",
)


def normalize(text: str) -> str:
    for src, dst in REPLACEMENTS.items():
        text = text.replace(src, dst)
    return text


def extract_blocks(pdf_path: Path) -> list[dict]:
    doc = fitz.open(pdf_path)
    blocks: list[dict] = []

    for page_no, page in enumerate(doc, start=1):
        for block in page.get_text("dict")["blocks"]:
            if block["type"] != 0:
                continue

            spans = [
                span
                for line in block["lines"]
                for span in line["spans"]
                if span["text"]
            ]
            if not spans:
                continue

            base_x = min(span["bbox"][0] for span in spans)
            fonts = sorted({span["font"] for span in spans})
            lines: list[str] = []

            for line in block["lines"]:
                line_spans = [span for span in line["spans"] if span["text"]]
                if not line_spans:
                    continue

                raw = ""
                cursor = 0
                for span in line_spans:
                    x = max(0, int(round((span["bbox"][0] - base_x) / 4.8)))
                    if x > cursor:
                        raw += " " * (x - cursor)
                        cursor = x

                    text = normalize(span["text"])
                    raw += text
                    cursor += len(text)

                lines.append(raw.rstrip())

            if not any(line.strip() for line in lines):
                continue

            text = " ".join(line.strip() for line in lines if line.strip())
            blocks.append(
                {
                    "page": page_no,
                    "bbox": block["bbox"],
                    "fonts": fonts,
                    "lines": lines,
                    "text": normalize(text),
                }
            )

    return blocks


def is_footer_page_number(block: dict) -> bool:
    text = block["text"].strip()
    return bool(re.fullmatch(r"\d+", text)) and block["bbox"][1] > 730


def join_wrapped(lines: list[str]) -> str:
    out = ""
    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        if not out:
            out = line
        elif out.endswith("-") and line[:1].islower():
            out = out[:-1] + line
        else:
            out += " " + line

    out = re.sub(r"\s+", " ", out).strip()
    out = re.sub(r"\s+([,;:)\]])", r"\1", out)
    out = re.sub(r"\s+\.(?=\s|$)", ".", out)
    out = re.sub(r"([(\[])\s+", r"\1", out)

    fixes = {
        "sum list": "sum_list",
        "rsum list": "rsum_list",
        "copy block": "copy_block",
        "Figure Figure 1": "Figure 1",
        "testing list.ys": "testing sum.ys",
        "this instructions": "this instruction",
        "(non-overlapping area) area of memory": "to a non-overlapping area of memory",
        "(non- overlapping area) area of memory": "to a non-overlapping area of memory",
        "another (non-overlapping area) area of memory": "a non-overlapping area of memory",
        "to another (non-overlapping area) area of memory": "to a non-overlapping area of memory",
        "to another nonoverlapping area of memory": "to another non-overlapping area of memory",
        "semanticspreserving": "semantics-preserving",
        "nonoverlapping": "non-overlapping",
        "in../y86-code": "in ../y86-code",
        "file../y86-code/README": "file ../y86-code/README",
    }
    for src, dst in fixes.items():
        out = out.replace(src, dst)

    out = re.sub(r"\bthe CPE is C/N\b", "the CPE is $C/N$", out)
    out = out.replace("for a CPE of 897/63 = 14.24.", "for a CPE of $897/63 = 14.24$.")
    out = out.replace("Harry Bovik (bovik@cs.cmu.edu )", "Harry Bovik (bovik@cs.cmu.edu)")
    out = out.replace(
        "from one part of memory to another (non-overlapping area) area of memory",
        "from one part of memory to a non-overlapping area of memory",
    )

    return out


def is_numeric_heading(block: dict) -> bool:
    lines = [line for line in block["lines"] if line.strip()]
    return (
        any(font.endswith("Medi") for font in block["fonts"])
        and len(lines) == 2
        and re.fullmatch(r"\d+", lines[0].strip()) is not None
    )


def is_note(block: dict) -> bool:
    return join_wrapped(block["lines"]).startswith("SITE-SPECIFIC:")


def is_figure_caption(block: dict) -> bool:
    return join_wrapped(block["lines"]).startswith("Figure ")


def is_subheading(block: dict) -> bool:
    text = join_wrapped(block["lines"])
    if is_note(block) or is_figure_caption(block):
        return False
    if text.endswith("."):
        return False
    if len(text) >= 90:
        return False
    if len([line for line in block["lines"] if line.strip()]) > 2:
        return False

    if any(font.endswith("Medi") or "Bold" in font for font in block["fonts"]):
        return True
    return False


def is_command_block(lines: list[str]) -> bool:
    stripped = [line.strip() for line in lines if line.strip()]
    return any(line in {"unix>", "unix"} or line.startswith("unix>") for line in stripped)


def is_monospace_block(block: dict) -> bool:
    return all(font.startswith("NimbusMonL") for font in block["fonts"])


def is_code_block(block: dict) -> bool:
    if is_command_block(block["lines"]):
        return True
    if not is_monospace_block(block):
        return False

    stripped = [line for line in block["lines"] if line.strip()]
    if not stripped:
        return False

    numbered_hits = sum(
        1 for line in stripped if re.match(r"^\s*\d+(?:\s+|$)", line) or line.strip().isdigit()
    )
    if numbered_hits >= max(1, len(stripped) // 3):
        return True

    hint_hits = sum(any(token in line for token in ASM_HINTS + C_HINTS) for line in stripped)
    if hint_hits >= 1:
        return True

    if len(stripped) == 1 and any(ch in stripped[0] for ch in "/._-"):
        return True

    return False


def code_language(lines: list[str]) -> str:
    text = "\n".join(lines)
    if is_command_block(lines):
        return "text"
    asm_tokens = (".align", ".quad", "%rax", "%rdi", "%rsi", "%rdx", "irmovq", "mrmovq", "rmmovq", "xorq", "ncopy:")
    if any(token in text for token in asm_tokens):
        return "asm"
    if any(token in text for token in C_HINTS):
        return "c"
    return "text"


def clean_command_lines(lines: list[str]) -> list[str]:
    stripped = [line.strip() for line in lines if line.strip()]
    out: list[str] = []
    index = 0
    while index < len(stripped):
        line = stripped[index]
        if line in {"unix>", "unix"}:
            if index + 1 < len(stripped):
                out.append(f"unix> {' '.join(stripped[index + 1].split())}")
                index += 2
            else:
                out.append("unix>")
                index += 1
            continue

        out.append(" ".join(line.split()))
        index += 1

    return out


def clean_code_lines(lines: list[str]) -> list[str]:
    if is_command_block(lines):
        return clean_command_lines(lines)

    numbered = [line for line in lines if line.strip()]
    numbered_hits = sum(
        1 for line in numbered if re.match(r"^\s*\d+(?:\s+|$)", line) or line.strip().isdigit()
    )
    if numbered and numbered_hits >= max(1, len(numbered) // 3):
        cleaned: list[str] = []
        for line in lines:
            if not line.strip():
                cleaned.append("")
                continue
            if line.strip().isdigit():
                continue
            match = re.match(r"^\s*\d+\s*(.*)$", line)
            cleaned.append(match.group(1).rstrip() if match else line.rstrip())
        return cleaned

    return [line.rstrip() for line in lines]


def render_list_item(block: dict, nested: bool = False) -> str:
    text = join_wrapped(block["lines"])
    marker = "  - " if nested else "- "
    text = re.sub(r"^[•–-]\s*", "", text)
    return marker + text


def render_numbered_item(block: dict) -> str:
    text = join_wrapped(block["lines"])
    text = re.sub(r"^\d+\.\s*", "", text)
    return "1. " + text


def is_archlab_formula_block(block: dict) -> bool:
    text = join_wrapped(block["lines"])
    return (
        "S =" in text
        or "c > 10.5" in text
        or "7.50" in text
        or "CMEX10" in block["fonts"]
    )


def is_malloclab_formula_block(block: dict) -> bool:
    text = join_wrapped(block["lines"])
    return "CMEX10" in block["fonts"] or "Tlibc" == text or text in {"", ""}


def postprocess_markdown(markdown: str, source_name: str) -> str:
    if source_name == "malloclab":
        markdown = markdown.replace(
            "Ideally, the performance index will reach P = w + (1 - w) = 1 or 100%.",
            "Ideally, the performance index will reach $P = w + (1 - w) = 1$ or 100%.",
        )

    if source_name == "cachelab":
        markdown = markdown.replace(
            "The transpose of A, denoted AT, is a matrix such that Aij = AT ji.",
            "The transpose of $A$, denoted $A^T$, is a matrix such that $A_{ij} = A^T_{ji}$.",
        )
        markdown = markdown.replace(
            "Number of set index bits (S = 2s is the number of sets)",
            "Number of set index bits ($S = 2^s$ is the number of sets)",
        )
        markdown = markdown.replace(
            "Number of block bits (B = 2b is the block size)",
            "Number of block bits ($B = 2^b$ is the block size)",
        )

    if source_name == "datalab":
        markdown = markdown.replace("True if 0x30 ≤ x ≤.", "True if 0x30 ≤ x ≤ 0x39.")
        markdown = markdown.replace("logicalNeg(x))", "logicalNeg(x)")

    return markdown


def render_markdown(blocks: list[dict], source_name: str) -> str:
    out: list[str] = []
    code_buffer: list[str] = []
    code_page = -1
    code_kind = ""
    skip_archlab_formula = False
    skip_malloclab_formula = False

    def flush_code() -> None:
        nonlocal code_buffer, code_page, code_kind
        if not code_buffer:
            return
        code_lang = code_language(code_buffer)
        out.append(f"```{code_lang}".rstrip())
        out.extend(code_buffer)
        out.append("```")
        out.append("")
        code_buffer = []
        code_page = -1
        code_kind = ""

    for index, block in enumerate(blocks):
        if is_footer_page_number(block):
            continue

        text = join_wrapped(block["lines"])

        if skip_archlab_formula:
            if is_archlab_formula_block(block):
                continue
            skip_archlab_formula = False

        if skip_malloclab_formula:
            if not text.startswith("where U is your space utilization"):
                continue
            skip_malloclab_formula = False

        if source_name == "archlab" and "your score S for this portion of the lab will be:" in text:
            flush_code()
            out.append(text)
            out.append("")
            out.append("$$")
            out.append(r"S = \begin{cases}")
            out.append(r"0, & c > 10.5 \\")
            out.append(r"20 \cdot (10.5 - c), & 7.50 \le c \le 10.50 \\")
            out.append(r"60, & c < 7.50")
            out.append(r"\end{cases}")
            out.append("$$")
            out.append("")
            skip_archlab_formula = True
            continue

        if source_name == "malloclab" and "computing a performance index" in text:
            flush_code()
            out.append(text)
            out.append("")
            out.append("$$")
            out.append(r"P = wU + (1 - w)\min\left(1, \frac{T}{T_{\mathrm{libc}}}\right)")
            out.append("$$")
            out.append("")
            skip_malloclab_formula = True
            continue

        if index == 0:
            flush_code()
            title_lines = [line.strip() for line in block["lines"] if line.strip()]
            out.append(f"# {title_lines[1]}")
            out.append("")
            out.append(title_lines[0] + "  ")
            out.append(re.sub(r"\s+", " ", title_lines[2]).replace("Assigned: ", "Assigned: "))
            out.append("")
            continue

        if is_numeric_heading(block):
            flush_code()
            lines = [line.strip() for line in block["lines"] if line.strip()]
            out.append(f"## {lines[0]} {lines[1]}")
            out.append("")
            continue

        if is_note(block):
            flush_code()
            out.append("> " + join_wrapped(block["lines"]))
            out.append("")
            continue

        if is_figure_caption(block):
            flush_code()
            out.append(f"*{join_wrapped(block['lines'])}*")
            out.append("")
            continue

        first_line = next((line.lstrip() for line in block["lines"] if line.strip()), "")

        if first_line.startswith("•"):
            flush_code()
            out.append(render_list_item(block))
            out.append("")
            continue

        if first_line.startswith("–") or first_line.startswith("- "):
            flush_code()
            out.append(render_list_item(block, nested=True))
            out.append("")
            continue

        if re.match(r"^\d+\.\s+", first_line):
            flush_code()
            out.append(render_numbered_item(block))
            out.append("")
            continue

        if re.match(r"^0x[0-9a-fA-F]+\s*:", first_line):
            flush_code()
            match = re.match(r"^(0x[0-9a-fA-F]+)\s*:\s*(.*)$", join_wrapped(block["lines"]))
            if match:
                out.append(f"- `{match.group(1)}`: {match.group(2)}")
                out.append("")
                continue

        if is_subheading(block):
            flush_code()
            out.append(f"### {join_wrapped(block['lines'])}")
            out.append("")
            continue

        if is_code_block(block):
            cleaned = clean_code_lines(block["lines"])
            kind = "command" if is_command_block(block["lines"]) else "code"
            if code_buffer and code_page == block["page"] and code_kind == kind:
                code_buffer.append("")
                code_buffer.extend(cleaned)
            else:
                flush_code()
                code_buffer = cleaned[:]
                code_page = block["page"]
                code_kind = kind
            continue

        flush_code()
        out.append(text)
        out.append("")

    flush_code()
    markdown = "\n".join(out)
    markdown = re.sub(r"\n{3,}", "\n\n", markdown).strip() + "\n"
    return markdown


def convert(pdf_path: Path, md_path: Path) -> None:
    blocks = extract_blocks(pdf_path)
    source_name = pdf_path.stem.lower()
    markdown = render_markdown(blocks, source_name)
    markdown = postprocess_markdown(markdown, source_name)
    md_path.write_text(markdown, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert archlab PDF to Markdown.")
    parser.add_argument("pdf", nargs="?", default="archlab.pdf", help="Input PDF path")
    parser.add_argument("md", nargs="?", default="archlab.md", help="Output Markdown path")
    args = parser.parse_args()

    convert(Path(args.pdf), Path(args.md))


if __name__ == "__main__":
    main()
