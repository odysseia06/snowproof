"""Design, test and review a game's interface in three separately approved layers.

    python snowproof.py <command> [...]        run it anywhere inside the game's folder

  Know where you are
    status                       what is approved, what changed, what comes next. Start every session with it
    init                         set up .snowproof/ and ui/ in the current folder
    discover                     what the game's code could show or offer, as suggestions
    impact [id]                  what needs another look, or everything that hangs on one element or token
  Work
    scope "goal" --may hud:art   promise what a change may touch; `scope` alone checks the promise
    diff [surface] [layer]       what differs from the approved version
    check                        do the files, and everything that was drawn, agree with each other
    tokens --as unity            the approved tokens as code for the game
  Pictures
    shoot hud --mock grey        pictures of every moment from mockups; --game for the game itself
    measure                      contrast, size, clipping and how much of the view is covered
    sheet hud airmail [--weak]   all pictures on one page, or the worst texts enlarged
    board                        the page on which the owner compares and chooses
    press scene.png --out a.png  a render or drawing, printed in the approved ink and colours
    kit hud --pictures art/hud   a folder for whoever draws it by hand: canvases, states, places for words
  Decisions (only with the owner's own words)
    approve hud layout --said "..."
    reopen hud layout panel --because "..."
    restore hud layout           put the last approved version back

Needs Python 3.10 with pyyaml, pillow and numpy. Mockups also need an installed Chrome, Edge or Chromium.
"""

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from sp import approvals as agreed, board, change, check, discover, handmade, press, shoot, sources, tokens
    from sp.store import FILES, LAYERS, Project, Stop, dump, read, say, write
except ModuleNotFoundError as error:
    sys.exit(f"Missing Python package: {error.name}. Run: pip install pyyaml pillow numpy")

VERBS = {"semantics": "says", "layout": "stands", "art": "looks"}
IGNORE = "# Made again at any time. Everything else in .snowproof belongs in git.\nruns/\nscope/\nscope.yaml\nkit/\nreplaced/\nfound.yaml\nboard.html\n"


def init(args):
    root = Path.cwd()
    if (root / ".snowproof" / "config.yaml").exists():
        raise Stop("This game is set up already. Run `status`.")
    design = args.design or ("ui" if not (root / "ui").exists() else "ui-design")
    engines = discover.detect(root)
    config = {"design": design, "engine": args.engine or (engines[0] if engines else "custom"),
              "sizes": ["1280x720", "1920x1080", "2560x1080"], "keys": {}, "settings": {}, "capture": None}
    notes = {"design": "the folder with the three layers of every surface", "engine": "which patterns `discover` uses: " + ", ".join(k for k in discover.engines() if k != "any"),
             "sizes": "the picture sizes the game has to work at", "keys": "input action: the label a mockup shows, such as `use: E`. The game reads the real one from the player's keyboard",
             "settings": "other ways to play, for `shoot hud --with gamepad`. Each has keys: {use: A}, scale: 1.25, words: lang/de.json or longer: 1.35",
             "capture": "the command that stages moments in the game, or one each under windows, macos and linux. {plan} is the file with the moments, {out} the folder for the pictures"}
    write(root / ".snowproof" / "config.yaml", "".join(f"# {notes[k]}\n{dump({k: v})}" for k, v in config.items()))
    write(root / ".snowproof" / ".gitignore", IGNORE)
    (root / design / "shared").mkdir(parents=True, exist_ok=True)
    say(f"Set up .snowproof/ for {config['engine']}. The design files go in {design}/, which is still empty." + (f" Also found: {', '.join(engines[1:])}." if engines[1:] else ""))
    say("Next: read reference/start.md and write GAME.md with the owner." if not (root / "GAME.md").exists() else "Next: `status`.")


def status(args, project):
    say(f"{project.root.name}   engine {project.config.get('engine')}   design in {project.short(project.ui)}/   "
        + ("GAME.md" if (project.root / "GAME.md").exists() else "no GAME.md"))
    approvals = agreed.Approvals(project)
    scope, inside, outside = change.check_scope(project)
    if scope:
        say(f"Scope: {scope['goal']} ({', '.join(scope['may'])}). {len(inside)} changes inside, {len(outside)} outside"
            + (". Run `scope` to see them" if outside else ""))
    rows = []
    for surface in [*project.surfaces(), *(["shared"] if project.shared.parts else [])]:
        for layer in LAYERS if surface != "shared" else ("art",):
            counts = {}
            for state, _ in approvals.status(surface, layer).values():
                counts[state] = counts.get(state, 0) + 1
            rows.append((surface if layer == LAYERS[0] or surface == "shared" else "", layer, ", ".join(f"{n} {'with an open question' if s == 'open' else s}" for s, n in counts.items()) or "not written yet"))
    if rows:
        say()
    for surface, layer, text in rows:
        say(f"{surface:<14} {layer:<10} {text}")
    for surface in project.surfaces():
        for sheet in project.sheets(surface):
            done, needed = handmade.progress(project, surface, sheet)
            say(f"{surface:<14} {sheet.name:<10} {done} of {needed} pictures are in {sheet.data['pictures']}/" + ("" if done == needed else f". `kit {surface} --look {sheet.name}` lists the rest"))
    waiting = [f for f in change.attention(project) if f[4] not in ("new", "open")]
    if waiting:
        say("\nNeeds another look")
        for _, surface, layer, part, state, why in waiting[:20]:
            say(f"  {surface}.{part}  {layer}: {state}" + (f", {why}" if why else ""))
        if len(waiting) > 20:
            say(f"  ... {len(waiting) - 20} more: run `impact`")
    asked = [(s, q) for s in project.surfaces() for q in project.questions(s)]
    if asked:
        say("\nOpen questions for the owner")
        for surface, question in asked:
            say(f"  {surface}.{question.get('about')}: {question.get('question')}")
    say("\nNext: " + following(project, approvals, asked, outside))


def following(project, approvals, asked, outside):
    if not (project.root / "GAME.md").exists():
        return "write GAME.md with the owner (reference/start.md)."
    wishes = "" if (project.shared.folder / "direction.md").exists() else "ask the owner what they want from it (reference/brainstorm.md), then "
    if not project.surfaces():
        return wishes + "describe what the first surface tells the player and lets them do (reference/meaning.md)."
    if outside:
        return "something outside the agreed scope changed. Put it back, or ask the owner to widen the scope."
    if asked:
        return "ask the owner the open questions."
    guides = {"semantics": "reference/meaning.md", "layout": "reference/layout.md", "art": "reference/art.md"}
    for surface in project.surfaces():
        for layer in LAYERS:
            if not project.layer(surface, layer):
                return f"{surface} has no {layer} yet ({guides[layer]})." + (" Nothing says what the owner wants it to look like: brainstorm first (reference/brainstorm.md)." if wishes and layer == "art" else "")
            states = {state for state, _ in approvals.status(surface, layer).values()}
            if states - {"approved"}:
                return f"show the owner {surface} {layer} on the board and ask for a yes ({guides[layer]})."
    return "nothing waits for the owner. Before changing anything, set a `scope`."


def show_problems(title, items, marks=""):
    if items:
        say(f"\n{title}")
        for where, text in items:
            say(f"  {where}: {text}" if where else f"  {text}")


def run_check(args, project, shot=None):
    report = check.Report()
    check.files(project, report)
    check.settings(project, report)
    check.components(project, report)
    handmade.sound(project, report)
    show_problems("Wrong", report.errors)
    show_problems("Worth a look", report.warnings)
    wrong = len(report.errors)
    variants, asked, small = shot or (None, None, None)
    jumps, old, hints, approvals = [], [], len(report.warnings), agreed.Approvals(project)
    results = check.pictures(project, args.surface, variants, asked, small, jumps, old)
    for (surface, variant), by_size in results.items():
        count = sum(len(p) for shots in by_size.values() for p in shots.values())
        counts = {}
        for size, shots in by_size.items():
            counts.setdefault(len(shots), []).append(size)
        say(f"\n{surface} {variant}: " + ", ".join(f"{n} moment{'s' * (n > 1)} at {', '.join(names)}" for n, names in counts.items()) + ": "
            + (f"{count} break{'s' * (count > 1)} with the agreed layers" if count else "shows what was agreed, where it was agreed"))
        wrong += count
        lines = {}
        for size, shots in by_size.items():
            for moment, problems in shots.items():
                for layer, element, text in problems:
                    lines.setdefault((layer, element, re.sub(r"\d+ px", "px", text)), (text, []))[1].append(f"{moment} {size}")
        for (layer, element, _), (text, places) in lines.items():
            say(f"  {layer}: {(element + ' ') if element else ''}{text}   ({places[0]}" + (f" and {len(places) - 1} more)" if len(places) > 1 else ")"))
        moved = {}
        for name, by, size, element, off, before, after in jumps:
            if (name, by) == (surface, variant):
                moved.setdefault(element, []).append((off, before, after, size))
        hints += len(moved)
        for element, times in moved.items():
            off, before, after, size = max(times)
            say(f"  worth a look: {element} moves {off:.0f} px between {before} and {after} at {size}" + (f", and {len(times) - 1} times more" if len(times) > 1 else ""))
        apart = {}
        for element, off, moment, size in check.unlike(project, surface, by_size, variant) if variant.split("+")[0] == "game" else []:
            apart.setdefault(element, []).append((off, moment, size))
        for element, times in apart.items():
            off, moment, size = max(times)
            hints += 1
            say(f"  worth a look: {element} is up to {off:.0f} px off from the approved mockup   ({moment} {size}" + (f" and {len(times) - 1} more)" if len(times) > 1 else ")"))
        extra = check.unagreed(project, approvals, surface, variant, by_size)
        if extra:
            hints += 1
            say("  worth a look: words that nobody agreed to: " + ", ".join(f"{text!r} ({element})" for text, element in extra[:12])
                + (f" and {len(extra) - 12} more" if len(extra) > 12 else "") + ". Does the player need each of them? See reference/words.md")
    late = {}
    for surface, variant, size, moments in old:
        late.setdefault((surface, variant), set()).update(moments)
    for (surface, variant), moments in late.items():
        wrong += 1
        say(f"\n{surface} {variant}: {len(moments)} moments were shot before the design changed, so they prove nothing now. Shoot them again.")
    surfaces = [args.surface] if args.surface else project.surfaces()
    links = sum(len(e[f]) if isinstance(e[f], list) else 1 for s in surfaces for e in project.elements(s).values() for f in ("source", "command")
                if isinstance(e, dict) and e.get(f) and not sources.planned(e[f]))
    say(f"\n{wrong} wrong, {hints} worth a look. Looked at {', '.join(surfaces)}: {sum(len(project.elements(s)) for s in surfaces)} elements, "
        f"{sum(len(project.moments(s)) for s in surfaces)} moments, {links} links to the code" + (", and all pictures." if results else ". No pictures yet: run `shoot`."))
    return 1 if wrong else 0


def run_measure(args, project):
    from concurrent.futures import ProcessPoolExecutor
    from sp import measure
    folders = [(surface, variant, size) for surface, variant, folder in check.run_folders(project, args.surface, [args.variant] if args.variant else None)
               for size in check.sizes(folder)]
    if not folders:
        raise Stop("No pictures to measure. Run `shoot` first.")
    with ProcessPoolExecutor(max(1, min(len(folders), (os.cpu_count() or 2) // 2, 6))) as pool:
        measured = list(pool.map(measure.folder, [size for _, _, size in folders]))
    total = 0
    for (surface, variant, size), results in zip(folders, measured):
        problems = sum(bool(t["problems"]) for r in results for t in r["texts"])
        total += problems
        covered = max((r["covered"] for r in results), default=0)
        say(f"{surface} {variant} {size.name}: {sum(len(r['texts']) for r in results)} texts, {problems} with a problem. Covers up to {covered}% of the view")
        for result in results if problems or args.all else []:
            if args.all or any(t["problems"] for t in result["texts"]):
                measure.show(result, args.all)
    return 1 if total else 0


def run_sheet(args, project):
    from sp import sheet
    folder = project.state / "runs" / args.surface / args.variant
    if not folder.is_dir():
        raise Stop(f"No pictures in {project.short(folder)}. Run `shoot` first.")
    only = args.only or []
    sizes = check.sizes(folder)
    if args.beside:
        other = project.state / "runs" / args.surface / args.beside
        if not other.is_dir():
            raise Stop(f"No pictures in {project.short(other)}. Run `shoot` first.")
        sheet.beside(sizes[-1:] if not only else sizes, other, only, folder / f"beside-{args.beside}.png")
    elif args.weak:
        sheet.weak(sizes, only, folder / "weak.png")
    else:
        sheet.grid(sizes, only, args.gray, folder / ("sheet-gray.jpg" if args.gray else "sheet.jpg"))


def run_shoot(args, project):
    sizes = args.sizes
    only = args.only
    if args.game:
        shot = shoot.in_game(project, args.surface, sizes, only, args.settings)
    else:
        shot = shoot.in_browser(project, args.surface, args.mock or ["grey"], args.layout, sizes, only, args.url, args.settings)
    return run_check(args, project, shot) if args.check else 0


def run_scope(args, project):
    if args.goal:
        may, files = args.may or [], args.files or []
        if not may and not files:
            raise Stop("Say what may change: --may hud:art, --may hud.lift-gas:layout, --may shared:art, or --files Source/Hud*")
        change.set_scope(project, args.goal, may, files)
        say(f"Scope set: {args.goal}. May change: {', '.join([*may, *files])}")
        return 0
    if args.end:
        change.scope_file(project).unlink(missing_ok=True)
        say("Scope ended.")
        return 0
    scope, inside, outside = change.check_scope(project)
    if not scope:
        raise Stop('No scope is set. Before a change, run: scope "what it is for" --may hud:art')
    say(f"{scope['goal']}   may change: {', '.join([*scope['may'], *scope.get('files', [])])}")
    for title, items in (("Inside the scope", inside), ("OUTSIDE the scope", outside)):
        if items:
            say(f"\n{title}")
            for name, lines in items:
                say(f"  {name}")
                for line in lines[:12]:
                    say(f"      {line}")
    if not inside and not outside:
        say("Nothing has changed yet.")
    return 1 if outside else 0


def run_diff(args, project):
    approvals, shown = agreed.Approvals(project), 0
    for surface, layer in agreed.all_layers(project):
        if (args.surface and surface != args.surface) or (args.layer and layer != args.layer):
            continue
        for part, (state, _) in approvals.status(surface, layer).items():
            if state not in ("changed", "gone", "reopened", "look again"):
                continue
            old, new = approvals.before(surface, layer, part), project.parts(surface, layer).get(part)
            lines = agreed.differences(old if old is not None else {}, new if new is not None else {})
            if lines:
                shown += 1
                say(f"{surface}.{part}  {layer}")
                for line in lines:
                    say(f"    {line}")
    say(f"{shown} parts differ from what was approved." if shown else "Everything approved is as it was.")


def run_impact(args, project):
    if args.id:
        for title, values in change.hangs_on(project, args.id):
            if values:
                say(f"{title:<22} {', '.join(map(str, values))}")
        return
    found = [f for f in change.attention(project) if f[4] not in ("new", "open")]
    if not found:
        say("Nothing approved is affected by what changed.")
        return
    say("The smallest review that covers what changed, in this order:\n")
    for number, (_, surface, layer, part, state, why) in enumerate(found, 1):
        say(f"{number}. {surface}.{part}  {layer}: {state}" + (f", {why}" if why else ""))
        if part.startswith("(scenario "):
            say(f"      then moments {', '.join(m['name'] for m in project.moments(surface) if m['file'].stem == part[10:-1])}")
        if layer != "semantics" or part.startswith("("):
            continue
        region = project.region_of(surface, part)
        after = [f"layout {region}"] if region else []
        after += [f"art {part}"] if part in project.parts(surface, "art") else []
        moments = change.staged(project, surface, part)
        say("      then " + ", ".join(after + ([f"moments {', '.join(moments)}"] if moments else [])) if after or moments else "")


def parts(value):
    return [part.strip() for part in value.split(",") if part.strip()]


SEVERAL = {"action": "extend", "type": parts}  # `--only a,b` and `--only a --only b` mean the same.


def main(words=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS)
    parser.add_argument("--in", dest="folder", help="the game's folder, when you are somewhere else")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def add(name, run, *arguments):
        sub = commands.add_parser(name)
        for flags, options in arguments:
            sub.add_argument(*flags.split(), **options)
        sub.set_defaults(run=run)

    surface, layer = ("surface", {}), ("layer", {"choices": LAYERS})
    some_surface = ("surface", {"nargs": "?"})
    add("init", init, ("--design", {}), ("--engine", {}))
    add("status", status)
    add("discover", lambda a, p: discover.run(p, a.engine, a.all), ("--engine", {}), ("--all", {"action": "store_true"}))
    add("impact", run_impact, ("id", {"nargs": "?"}))
    add("scope", run_scope, ("goal", {"nargs": "?"}), ("--may", SEVERAL), ("--files", SEVERAL), ("--end", {"action": "store_true"}))
    add("diff", run_diff, some_surface, ("layer", {"nargs": "?", "choices": LAYERS}))
    add("check", run_check, some_surface)
    add("tokens", lambda a, p: tokens.export(p, a.form, a.out), ("--as", {"dest": "form", "choices": list(tokens.FORMS), "required": True}), ("--out", {}))
    add("shoot", run_shoot, surface, ("--mock", SEVERAL), ("--layout", {}), ("--with", {**SEVERAL, "dest": "settings"}), ("--url", {}), ("--game", {"action": "store_true"}),
        ("--sizes", SEVERAL), ("--only", SEVERAL), ("--check", {"action": "store_true"}))
    add("measure", run_measure, some_surface, ("variant", {"nargs": "?"}), ("--all", {"action": "store_true"}))
    add("sheet", run_sheet, surface, ("variant", {}), ("--only", SEVERAL), ("--gray", {"action": "store_true"}), ("--weak", {"action": "store_true"}), ("--beside", {}))
    add("board", lambda a, p: say(f"Open {board.build(p)}"))
    add("press", lambda a, p: press.run(p, a.picture, a.out, a.colours, a.lines, a.drawn, a.size), ("picture", {}), ("--out", {"required": True}),
        ("--colours", SEVERAL), ("--lines", {"type": float, "default": 6}), ("--drawn", {"action": "store_true"}), ("--size", {}))
    add("kit", lambda a, p: handmade.kit(p, a.surface, a.look, a.pictures, a.scale, a.model), surface, ("--look", {"default": "handmade"}), ("--pictures", {}),
        ("--scale", {"type": float}), ("--from", {"dest": "model"}))
    add("approve", run_approve, surface, layer, ("--said", {"required": True}), ("--only", SEVERAL))
    add("reopen", run_reopen, surface, layer, ("parts", {"nargs": "+"}), ("--because", {"required": True}))
    add("restore", run_restore, surface, layer, ("--at", {"type": int}))
    args = parser.parse_args(words)
    if not args.command:
        parser.print_help()
        return 0
    if args.command == "init":
        return init(args) or 0
    return args.run(args, Project.find(args.folder)) or 0


def run_approve(args, project):
    entry = agreed.Approvals(project).approve(args.surface, args.layer, args.said, args.only, check.own_words(project, args.surface) if args.layer == "art" and args.surface != "shared" else None)
    say(f"Approved {args.surface} {args.layer}, number {entry['id']}: {', '.join(entry['parts'])}")


def run_reopen(args, project):
    agreed.Approvals(project).reopen(args.surface, args.layer, args.parts, args.because)
    say(f"Reopened {args.surface} {args.layer}: {', '.join(args.parts)}")


def run_restore(args, project):
    entry, files = agreed.Approvals(project).restore(args.surface, args.layer, args.at)
    say(f"Put back number {entry['id']} from {entry['on']}: {', '.join(files) or 'nothing differed'}. What was there is in .snowproof/replaced/")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Stop as stop:
        sys.exit(f"{stop}")
