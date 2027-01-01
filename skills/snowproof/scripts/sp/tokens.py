"""The approved tokens as code, so the game and the design can't drift apart by hand-copying."""

import re

from .store import Stop, say, write

NOTE = "Written by snowproof.py from ui/shared/tokens.yaml. Change the design, then run `tokens` again."


def flat(tokens):
    for group, entries in tokens.items():
        for name, value in (entries.items() if isinstance(entries, dict) else []):
            if isinstance(value, dict):
                for field, item in value.items():
                    yield group, f"{name}-{field}", item
            else:
                yield group, str(name), value


def words(*names):
    return [w for name in names for w in re.split(r"[^A-Za-z0-9]+", str(name)) if w]


def pascal(*names):
    return "".join(w[:1].upper() + w[1:] for w in words(*names))


def snake(*names):
    return "_".join(words(*names)).lower()


def rgba(value):
    found = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", str(value))
    return [int(found[1][i:i + 2], 16) for i in (0, 2, 4)] + [int(found[2] or "ff", 16)] if found else None


def quoted(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def number(value, suffix=""):
    return f"{value}{suffix}" if isinstance(value, float) else str(value)


def css(rows):
    """Colours keep their bare name: --ink. Everything else carries its group: --space-gap."""
    def line(g, n, v):
        number = isinstance(v, (int, float))
        unit = "ms" if number and g in ("motion", "time") else "px" if number and (g in ("space", "size", "edge") or n.endswith("-size")) else ""
        return f"  --{'-'.join(words(*([] if g in ('colours', 'colors') else [g]), n)).lower()}: {v}{unit};\n"
    return "/* %s */\n:root {\n%s}\n" % (NOTE, "".join(line(*r) for r in rows))


def unity(rows):
    def line(g, n, v):
        c = rgba(v)
        if c:
            return f"    public static readonly Color32 {pascal(g, n)} = new Color32({', '.join(map(str, c))});"
        kind = "const string" if isinstance(v, str) else "const float"
        return f"    public {kind} {pascal(g, n)} = {quoted(v) if isinstance(v, str) else f'{v}f'};"
    return f"// {NOTE}\nusing UnityEngine;\n\npublic static class UiTokens\n{{\n" + "\n".join(line(*r) for r in rows) + "\n}\n"


def csharp(rows):
    """Plain C#, for MonoGame, Godot with C#, WinForms and others. Colours as 0xAARRGGBB."""
    def line(g, n, v):
        c = rgba(v)
        if c:
            return f"    public const uint {pascal(g, n)} = 0x{c[3]:02X}{c[0]:02X}{c[1]:02X}{c[2]:02X};"
        return f"    public const string {pascal(g, n)} = {quoted(v)};" if isinstance(v, str) else f"    public const float {pascal(g, n)} = {v}f;"
    return f"// {NOTE}\npublic static class UiTokens\n{{\n" + "\n".join(line(*r) for r in rows) + "\n}\n"


def unreal(rows):
    def line(g, n, v):
        c = rgba(v)
        if c:
            return f"    inline const FColor {pascal(g, n)}({', '.join(map(str, c))});"
        return f"    inline const FString {pascal(g, n)} = TEXT({quoted(v)});" if isinstance(v, str) else f"    inline constexpr float {pascal(g, n)} = {float(v)}f;"
    return f"// {NOTE}\n#pragma once\n#include \"CoreMinimal.h\"\n\nnamespace UiTokens\n{{\n" + "\n".join(line(*r) for r in rows) + "\n}\n"


def godot(rows):
    def line(g, n, v):
        c = rgba(v)
        return f"const {snake(g, n).upper()} := " + (f'Color("{v}")' if c else quoted(v) if isinstance(v, str) else number(v))
    return f"# {NOTE}\nclass_name UiTokens\n\n" + "\n".join(line(*r) for r in rows) + "\n"


def rust(rows):
    def line(g, n, v):
        c = rgba(v)
        name = snake(g, n).upper()
        if c:
            return f"pub const {name}: [u8; 4] = {c};"
        return f"pub const {name}: &str = {quoted(v)};" if isinstance(v, str) else f"pub const {name}: f32 = {float(v)};"
    return f"// {NOTE}\n" + "\n".join(line(*r) for r in rows) + "\n"


def lua(rows):
    def line(g, n, v):
        c = rgba(v)
        value = "{ %s }" % ", ".join(f"{x / 255:.4f}" for x in c) if c else quoted(v) if isinstance(v, str) else number(v)
        return f"  {snake(g, n)} = {value},"
    return f"-- {NOTE}\nreturn {{\n" + "\n".join(line(*r) for r in rows) + "\n}\n"


FORMS = {"css": css, "csharp": csharp, "unity": unity, "unreal": unreal, "godot": godot, "rust": rust, "lua": lua}


def rows_of(project):
    return [(g, n, str(v).lower() if isinstance(v, bool) else v) for g, n, v in flat(project.shared.tokens) if not isinstance(v, (list, dict))]


def export(project, form, out=None):
    rows = rows_of(project)
    if not rows:
        raise Stop("ui/shared/tokens.yaml has no tokens yet.")
    text = FORMS[form](rows)
    if out:
        write(project.root / out, text)
        say(f"{len(rows)} tokens in {out}")
    else:
        say(text)
