"""What the owner said yes to, and what has changed since.

.snowproof/approvals.yaml is a log. Entries are only ever added to its end, so nothing that was
decided gets lost. Beside each entry, .snowproof/approved/ keeps the file as it was.
"""

import shutil

import yaml

from . import sources
from .store import FILES, LAYERS, MOCK, Layer, Shared, Stop, digest, dump, load_yaml, page_text, player_facing, read, today, told, write

KEPT = "pictures.yaml"  # Which pictures a version had. The files themselves are in approved/pictures/, each version once.


class Approvals:
    def __init__(self, project):
        self.project = project
        self.path = project.state / "approvals.yaml"
        data = (load_yaml(read(self.path), self.path) or {}) if self.path.exists() else {}
        self.log = data.get("log") or []
        self.now = {}  # (surface, layer, part) -> {"version", "entry", "against", "source"}
        for entry in self.log:
            for part, version in (entry.get("parts") or {}).items():
                key = (entry["surface"], entry["layer"], part)
                if entry["did"] == "approve":
                    if version is None:
                        self.now.pop(key, None)
                    else:
                        self.now[key] = {"version": version, "entry": entry, "reopened": None,
                                         "against": (entry.get("against") or {}).get(part) or {},
                                         "source": (entry.get("sources") or {}).get(part)}
                elif key in self.now:
                    self.now[key]["reopened"] = entry

    # What each part depends on in the layers before it.

    def upstream(self, surface, layer, part):
        project, needs = self.project, {}
        if surface == "shared" or part.startswith("("):
            return needs
        elements = project.elements(surface)
        if layer == "layout":
            region = project.parts(surface, "layout").get(part) or {}
            for name in region.get("holds") or []:
                if name in elements:
                    needs[f"semantics {name}"] = digest(player_facing(elements[name]))
        if layer == "art":
            if part in elements:
                needs[f"semantics {part}"] = digest(player_facing(elements[part]))
            region = project.region_of(surface, part)
            if region:
                needs[f"layout {region}"] = digest(project.parts(surface, "layout")[region])
            for token in sorted(project.art_tokens(surface, part)):
                needs[f"token {token}"] = digest(project.shared.token_names.get(token))
            sheet = project.approved_sheet(surface)
            for name, version in sheet.versions(part).items() if sheet and part in sheet.elements else []:
                needs[f"picture {name}"] = version
        return needs

    def status(self, surface, layer):
        """Every part with its state and, when it needs another look, why."""
        found = {}
        asked = {str(q.get("about", "")).split(".")[-1] for q in self.project.questions(surface)} if layer == "semantics" else set()
        parts = self.project.parts(surface, layer)
        for part, data in parts.items():
            known = self.now.get((surface, layer, part))
            if part in asked:
                found[part] = ("open", "has an open question")
            elif not known:
                found[part] = ("new", "never approved")
            elif known["reopened"]:
                found[part] = ("reopened", known["reopened"].get("because", ""))
            elif known["version"] != digest(data):
                found[part] = ("changed", f"differs from what was approved on {known['entry']['on']}")
            else:
                current = self.upstream(surface, layer, part)
                moved = [name for name, version in known["against"].items() if current.get(name) != version]
                moved += [name for name in current if name not in known["against"]]
                code = self.code_moved(data, known) if layer == "semantics" else None
                if moved:
                    found[part] = ("look again", "changed since: " + ", ".join(moved))
                elif code:
                    found[part] = ("look again", code)
                else:
                    found[part] = ("approved", known["entry"]["on"])
        for (s, l, part), known in self.now.items():
            if (s, l) == (surface, layer) and part not in parts:
                found[part] = ("gone", "approved, but no longer in the file")
        return found

    def code_moved(self, data, known):
        source = data.get("source") if isinstance(data, dict) else None
        if not source or not known["source"]:
            return None
        seen = sources.look(self.project.root, source)
        if seen["version"] == known["source"]:
            return None
        return f"its source changed: {source}" if seen["version"] else f"its source is gone: {source}"

    # Changing the log.

    def save(self, entry):
        self.log.append(entry)
        text = ("# What the owner approved, in order. Written by snowproof.py; add to it only through the tool.\n"
                + yaml.safe_dump({"log": self.log}, sort_keys=False, allow_unicode=True, width=110))
        write(self.path, text)

    def kept(self, entry):
        return self.project.state / "approved" / ("%04d-%s-%s" % (entry["id"], entry["surface"], entry["layer"]))

    def picture(self, name, version):
        return self.project.state / "approved" / "pictures" / (version + name[name.rindex("."):])

    def approve(self, surface, layer, said, only=None, words=None):
        """`words` are what the look writes beyond layer 1. With the look, the owner agrees to them."""
        project = self.project
        status = self.status(surface, layer)
        if not status:
            raise Stop(f"{surface} has no {layer} yet. Write {project.short(project.path(surface, layer))} first."
                       if surface != "shared" else "ui/shared has no tokens, components or design system yet.")
        unknown = [name for name in only or [] if name not in status]
        if unknown:
            raise Stop(f"{surface} {layer} has no part called {', '.join(unknown)}. It has: {', '.join(status)}")
        chosen = only or [name for name, (state, _) in status.items() if state != "approved"]
        if not chosen:
            raise Stop(f"Everything in {surface} {layer} is already approved.")
        waiting = [name for name in chosen if status[name][0] == "open"]
        if waiting:
            raise Stop(f"Still open: {', '.join(waiting)}. Ask the owner, write the answer into the element and take "
                       "the question out of `open`, or approve the other parts with --only.")
        self.check_order(surface, layer, chosen)
        sheet = project.approved_sheet(surface) if layer == "art" else None
        bare = [name for name in chosen if sheet and name in sheet.elements and not sheet.versions(name)]
        if bare:
            raise Stop(f"Nobody has drawn {', '.join(bare)} yet, so there is nothing to approve. Use --only for what is finished.")
        parts = project.parts(surface, layer)
        entry = {"id": (self.log[-1]["id"] + 1) if self.log else 1, "on": today(), "did": "approve", "surface": surface,
                 "layer": layer, "said": said, "parts": {name: digest(parts[name]) if name in parts else None for name in chosen}}
        against = {name: self.upstream(surface, layer, name) for name in chosen if name in parts}
        against = {name: needs for name, needs in against.items() if needs}
        if against:
            entry["against"] = against
        if "(mock)" in chosen and words is not None:
            entry["words"] = words
        if layer == "semantics":
            seen = {name: sources.look(project.root, parts[name]["source"])["version"] for name in chosen
                    if isinstance(parts.get(name), dict) and parts[name].get("source")}
            seen = {name: version for name, version in seen.items() if version}
            if seen:
                entry["sources"] = seen
        folder = self.kept(entry)
        if surface == "shared":
            for name in ("tokens.yaml", "components.yaml", "design-system.md"):
                if (project.shared.folder / name).exists():
                    write(folder / name, read(project.shared.folder / name))
        else:
            write(folder / FILES[layer], read(project.path(surface, layer)))
            for path, _ in project.scenarios(surface) if layer == "semantics" else []:
                write(folder / "scenarios" / path.name, read(path))
            mock = project.layer(surface, layer).data.get("mock")
            if mock:
                for path in map((project.root / mock).with_suffix, MOCK):
                    if path.exists():
                        write(folder / path.name, read(path))
            sheet = project.approved_sheet(surface) if layer == "art" else None
            if sheet:
                write(folder / KEPT, dump(sheet.versions()))
                for name, version in sheet.versions().items():
                    copy(project.root / name, self.picture(name, version))
        self.save(entry)
        return entry

    def check_order(self, surface, layer, chosen):
        """The first approval goes layer by layer: meaning, then place, then look."""
        if surface == "shared":
            return
        for name in chosen:
            for need in self.upstream(surface, layer, name):
                kind, _, part = need.partition(" ")
                if kind in ("token", "picture"):
                    continue
                state = self.status(surface, kind).get(part, ("new", ""))[0]
                if state not in ("approved", "look again"):
                    raise Stop(f"{surface} {layer} {name} rests on {kind} {part}, which is {state}. "
                               f"Get the {kind} approved first, or reopen it on purpose.")

    def reopen(self, surface, layer, parts, because):
        known = [p for (s, l, p) in self.now if (s, l) == (surface, layer)]
        unknown = [p for p in parts if p not in known]
        if unknown:
            raise Stop(f"Never approved in {surface} {layer}: {', '.join(unknown)}")
        entry = {"id": self.log[-1]["id"] + 1, "on": today(), "did": "reopen", "surface": surface, "layer": layer,
                 "because": because, "parts": {name: None for name in parts}}
        self.save(entry)
        return entry

    def before(self, surface, layer, part):
        """The approved data of one part, or None."""
        known = self.now.get((surface, layer, part))
        if not known:
            return None
        folder = self.kept(known["entry"])
        if surface == "shared":
            return Shared(folder).parts.get(part)
        if part.startswith("(scenario "):
            path = folder / "scenarios" / (part[10:-1] + ".yaml")
            return told(load_yaml(read(path), str(path)) or {}) if path.exists() else None
        path = folder / FILES[layer]
        if not path.exists():
            return None
        if part == "(mock)":
            mock = Layer(layer, read(path), str(path)).data.get("mock")
            page, pictures = folder / mock.rsplit("/")[-1], folder / KEPT
            return {"page": mock, "version": digest(page_text(page)), **({"pictures": load_yaml(read(pictures), KEPT) or {}} if pictures.exists() else {})}
        return Layer(layer, read(path), str(path)).parts.get(part)

    def restore(self, surface, layer, number=None):
        entries = [e for e in self.log if (e["surface"], e["layer"], e["did"]) == (surface, layer, "approve")
                   and (number is None or e["id"] == number)]
        if not entries:
            raise Stop(f"Nothing approved for {surface} {layer}" + (f" under number {number}." if number else "."))
        folder = self.kept(entries[-1])
        target = self.project.ui / surface
        put_back = []
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            if path.name == KEPT:
                for name, version in (load_yaml(read(path), KEPT) or {}).items():
                    place = self.project.root / name
                    if not place.exists() or place.read_bytes() != self.picture(name, version).read_bytes():
                        if place.exists():
                            copy(place, self.project.state / "replaced" / f"{surface}-{place.name}")
                        copy(self.picture(name, version), place)
                        put_back.append(name)
                continue
            if path.parent.name == "scenarios":
                place = target / "scenarios" / path.name
            elif path.name not in (*FILES.values(), "tokens.yaml", "components.yaml", "design-system.md"):
                mock = self.project.layer(surface, layer).data.get("mock") if self.project.layer(surface, layer) else None
                if not mock:
                    continue
                place = (self.project.root / mock).parent / path.name
            else:
                place = target / path.name
            if place.exists() and read(place) != read(path):
                write(self.project.state / "replaced" / f"{surface}-{place.name}", read(place))
            write(place, read(path))
            put_back.append(self.project.short(place))
        return entries[-1], put_back


def copy(source, target):
    if not target.exists() or target.read_bytes() != source.read_bytes():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def differences(old, new, path=""):
    """Readable lines for what changed between two values."""
    if isinstance(old, dict) and isinstance(new, dict):
        lines = []
        for key in list(dict.fromkeys([*old, *new])):
            here = f"{path}.{key}" if path else str(key)
            if key not in old:
                lines.append(f"+ {here}: {brief(new[key])}")
            elif key not in new:
                lines.append(f"- {here}: {brief(old[key])}")
            else:
                lines += differences(old[key], new[key], here)
        return lines
    if old == new:
        return []
    if isinstance(old, str) and isinstance(new, str) and "\n" in old + new:
        before, after = old.splitlines(), new.splitlines()
        return [f"- {line}" for line in before if line.strip() and line not in after] + \
               [f"+ {line}" for line in after if line.strip() and line not in before]
    return [f"~ {path or 'value'}: {brief(old)} -> {brief(new)}"]


def brief(value):
    text = value if isinstance(value, str) else dump(value).strip().replace("\n", "; ") if isinstance(value, dict) else str(value)
    text = text.replace("\n...", "")
    return text if len(text) < 110 else text[:107] + "..."


def all_layers(project):
    for surface in project.surfaces():
        for layer in LAYERS:
            if project.layer(surface, layer):
                yield surface, layer
    if project.shared.parts:
        yield "shared", "art"
