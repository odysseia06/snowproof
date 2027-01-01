"""Links from the design to the game's code: `path/to/file.ext:name`."""

import re

from .store import digest

NOT_YET = ("none yet", "none")
DEFINES = (r"\b(func|function|def|fn|sub|void|bool|int|float|double|string|var|let|const|val|signal|event|class|struct|enum|"
           r"interface|record|property|public|private|protected|internal|static|export|readonly|local|global|pub|auto|"
           r"UPROPERTY|UFUNCTION|get|set)\b")
# A method without any of those words: `offers() {`, `FText AShip::GasText() const`.
METHOD = r"^\s*(?!(?:if|else|while|for|foreach|switch|return|await|new|yield|throw|case|elif|not|and|or)\b)(?:[\w<>\[\],:*&~?]+[\s*&]+)*(?:\w+(?:::|\.))*%s\s*\((?:[^;{]*$|[^;{]*\)[^;{]*\{)"


def split(source):
    path, _, name = str(source).rpartition(":")
    if not path or re.fullmatch(r"[/\\].*", name):
        return str(source), ""
    return path, name


def planned(source):
    return not source or str(source).strip().lower() in NOT_YET


def look(root, source):
    """Where the named thing is now, and a version that changes when its code does."""
    sources = source if isinstance(source, list) else [source]
    found = [one(root, s) for s in sources if not planned(s)]
    if not found:
        return {"line": None, "version": None, "why": ""}
    missing = [f["why"] for f in found if f["why"]]
    return {"line": found[0]["line"], "version": None if missing else digest("".join(f["version"] for f in found)),
            "why": "; ".join(missing)}


def one(root, source):
    path, name = split(source)
    file = root / path
    if not file.is_file():
        return {"line": None, "version": None, "why": f"no file {path}"}
    lines = file.read_text(encoding="utf-8", errors="replace").splitlines()
    if not name:
        return {"line": 1, "version": digest("\n".join(lines)), "why": ""}
    last = re.split(r"[.#]|::", name)[-1]
    word = re.compile(r"(?<![\w-])%s(?![\w-])" % re.escape(last))
    hits = [i for i, text in enumerate(lines) if word.search(text)]
    if not hits:
        return {"line": None, "version": None, "why": f"no {name} in {path}"}
    method = re.compile(METHOD % re.escape(last))
    start = next((i for i in hits if method.match(lines[i]) or re.search(DEFINES + r"[^({=;]*$", lines[i][:word.search(lines[i]).start()])),
                 next((i for i in hits if not re.match(r"\s*(//|#(?!\[|define|include)|--|/?\*|;)", lines[i])), hits[0]))
    block = "\n".join(re.sub(r"\s+", " ", text).strip() for text in body(lines, start))
    return {"line": start + 1, "version": digest(block), "why": ""}


def body(lines, start, most=200):
    """The definition that begins on a line, by braces when it has them, otherwise by indentation."""
    block, depth, opened = [lines[start]], 0, False
    for i in range(start, min(start + most, len(lines))):
        text = lines[i]
        if i > start:
            block.append(text)
        depth += text.count("{") - text.count("}")
        opened = opened or "{" in text
        if opened and depth <= 0:
            return block
        if not opened and (";" in text or i - start >= 2):
            break
    if opened:
        return block
    indent = len(lines[start]) - len(lines[start].lstrip())
    block = [lines[start]]
    for text in lines[start + 1:start + most]:
        if text.strip() and len(text) - len(text.lstrip()) <= indent:
            break
        block.append(text)
    while block and not block[-1].strip():
        block.pop()
    return block
