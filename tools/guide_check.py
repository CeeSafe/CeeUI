#!/usr/bin/env python3
"""Compiles every CeeSafe example of the README, the documentation site (site/guide/*.md) and the AGENTS.md of a new app
against CeeUI.

An example is a fenced block whose language is `ceesafe`. What follows the language on the fence line says how it is
checked:

  ```ceesafe            a whole source file: it is checked as it stands (it imports ceeui itself)
  ```ceesafe frame      the body of a frame: statements checked inside
                            import ceeui;
                            public fn example<M: TextMetrics>(ui: borrow mut Ui, metrics: borrow M) { ... }
  ```ceesafe view       views: statements checked inside the same function, a @builder one (its views are drawn)
  ```ceesafe state      a whole source file that declares `App`, the state of the page's `app` examples after it
  ```ceesafe app        views with that state at hand: statements checked inside
                            @builder public fn example(ui: borrow mut Ui, app: borrow mut App) { ... }
  ```ceesafe program    a whole program with its window: it is checked as it stands, with ceeui-desktop, ceeui-fonts,
                        ceeui-svg, ceeui-images, ceeui-webview and ceeui-pdf too
  ```ceesafe skip       not checked (a fragment that cannot stand alone); the count of these is reported

A wrong example ends its fence line with what the compiler must answer, `fails N0241` or `warns N0410`, and is a problem
when the compiler says something else:

  ```ceesafe app fails N0241

A table under the line `<!-- guide_check: mistakes -->` is a list of mistakes. Every piece of code in a row's first cell
is an `app` example that must give the code named in its second, as an error or a warning, and the first piece of code in
its last cell must compile without either.

The links between the repository's Markdown files are checked too, as GitHub follows them: `./testing.md#frames` names a
file that is there and a heading in it. VitePress takes the same links, but would also take `./testing`, which GitHub
does not.

Each example is a package of its own that depends on ../ceeui by path, checked with `ceesafec check`: a library, or for a
`program` an executable.
A failure prints the page, the line the example begins at, and the compiler's errors with the page's own line numbers.

usage: python3 tools/guide_check.py [--ceesafec ceesafec] [--jobs N] [page.md ...]
"""

import argparse
import concurrent.futures
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(ROOT, "site", "guide")
FRAME_HEAD = "import ceeui;\n\npublic fn example<M: TextMetrics>(ui: borrow mut Ui, metrics: borrow M) {\n"
FRAME_TAIL = "}\n"
VIEW_HEAD = FRAME_HEAD.replace("public fn", "@builder public fn")


AGENTS = os.path.join(ROOT, "ceeui-pack", "template", "AGENTS.md")
APP_HEAD = "\n@builder public fn example(ui: borrow mut Ui, app: borrow mut App) {\n"
KINDS = ("file", "frame", "view", "state", "app", "program")
MISTAKES = "<!-- guide_check: mistakes -->"


def mistakes(row, number, state):
    """The examples of one row of a table of mistakes."""
    cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
    answer = re.search(r"N\d{4}", cells[1])
    right = re.search(r"`([^`]+)`", cells[-1])
    if not answer or not right:
        return [(number, "row", "", state)]
    wrong = [(number, "app gives " + answer.group(0), code + "\n", state) for code in re.findall(r"`([^`]+)`", cells[0])]
    return wrong + [(number, "app gives nothing", right.group(1) + "\n", state)]


def examples(path):
    """The examples of a page: (line of its first line of code, kind, code, the state before it)."""
    found = []
    kind = None
    code = []
    start = 0
    state = ""
    table = 0  # the lines of a table of mistakes so far, its head's two among them; 0 outside one
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            fence = re.match(r"^```(\S*)\s*(.*?)\s*$", line)
            if kind is None:
                if fence and fence.group(1) == "ceesafe":
                    kind = fence.group(2) or "file"
                    code = []
                    start = number + 1
                elif line.strip() == MISTAKES:
                    table = 1
                elif table and line.startswith("|"):
                    table += 1
                    if table > 3:
                        found += mistakes(line, number, state)
                elif table > 1:
                    table = 0
            elif fence and fence.group(1) == "":
                found.append((start, kind, "".join(code), state))
                if kind == "state":
                    state = "".join(code)
                kind = None
            else:
                code.append(line)
    return found


def check(ceesafec, work, page, start, kind, code, state):
    """One example: (page, line, kind, the compiler's errors or "")."""
    if kind == "skip":
        return (page, start, kind, "")
    if kind == "row":
        return (page, start, kind, "a row of mistakes needs an N code and, in its last cell, the right code")
    words = kind.split()
    base, wanted = words[0], words[1:]
    if base not in KINDS or (wanted and (len(wanted) != 2 or wanted[0] not in ("fails", "warns", "gives"))):
        return (page, start, kind, f"unknown kind of example: {kind!r}")
    if base == "app" and not state:
        return (page, start, kind, "an `app` example with no `state` example before it")
    package = tempfile.mkdtemp(prefix=f"{os.path.splitext(os.path.basename(page))[0]}_{start}_", dir=work)
    os.makedirs(os.path.join(package, "src"))
    program = base == "program"
    with open(os.path.join(package, "ceesafe.toml"), "w", encoding="utf-8") as f:
        f.write('[package]\nname = "example"\nversion = "0.1.0"\n'
                f'kind = "{"executable" if program else "library"}"\n\n[dependencies]\n')
        for name in ("ceeui", "ceeui-fonts", "ceeui-desktop", "ceeui-svg", "ceeui-images", "ceeui-webview", "ceeui-pdf") if program else ("ceeui",):
            f.write(f'{name.replace("-", "_")} = {{ path = "{os.path.join(ROOT, name)}" }}\n')
    head_lines = 0
    source = code
    if base == "frame":
        head_lines = FRAME_HEAD.count("\n")
        source = FRAME_HEAD + code + FRAME_TAIL
    elif base == "view":
        head_lines = VIEW_HEAD.count("\n")
        source = VIEW_HEAD + code + FRAME_TAIL
    elif base == "app":
        head_lines = (state + APP_HEAD).count("\n")
        source = state + APP_HEAD + code + FRAME_TAIL
    file = "main.cee" if program else "example.cee"
    with open(os.path.join(package, "src", file), "w", encoding="utf-8") as f:
        f.write(source)
    # A path dependency still wants its lock: made here, as `ceesafec fetch` writes it.
    fetched = subprocess.run([ceesafec, "fetch"], cwd=package, capture_output=True, text=True)
    if fetched.returncode != 0:
        said = fetched.stdout + fetched.stderr
        return (page, start, kind, said or f"ceesafec fetch ended with exit code {fetched.returncode}")
    done = subprocess.run([ceesafec, "check"], cwd=package, capture_output=True, text=True)
    output = done.stdout + done.stderr
    if wanted:
        # The first thing the compiler says is what a reader sees: it is what the page must name.
        said = re.search(r"(error|warning)\[(N\d{4})\]", output)
        level, answer = said.groups() if said else ("", "nothing")
        # An error ends the check with 1, and anything else with 0: a compiler that crashed has answered nothing.
        ended = done.returncode == (1 if level == "error" else 0)
        if ended and answer == wanted[1] and {"fails": "error", "warns": "warning"}.get(wanted[0], level) == level:
            return (page, start, kind, "")
        return (page, start, kind, f"the compiler gives {(level + ' ' + answer).strip()} (exit code {done.returncode}) for\n"
                f"{code}{output}")
    if done.returncode == 0 and "error" not in output:
        return (page, start, kind, "")
    if not output.strip():
        return (page, start, kind, f"the compiler ended with exit code {done.returncode} and said nothing")
    # The compiler's line numbers are the example file's: say the page's.
    def to_page(match):
        return f"{os.path.relpath(page, ROOT)}:{int(match.group(1)) - head_lines + start - 1}:"

    errors = [line for line in output.splitlines() if "warning[" not in line]
    return (page, start, kind, re.sub(r"src/(?:example|main)\.cee:(\d+):", to_page, "\n".join(errors)))


def prose(path):
    """A page's lines, with those inside fenced blocks empty."""
    lines = []
    fenced = False
    with open(path, encoding="utf-8") as f:
        for line in f:
            fence = line.lstrip().startswith("```")
            lines.append("" if fenced or fence else line)
            fenced = fenced != fence
    return lines


def anchors(path):
    """The anchors GitHub gives a page's headings."""
    found = set()
    for line in prose(path):
        heading = re.match(r"#{1,6}\s+(.*?)\s*$", line)
        if heading:
            text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading.group(1)).lower()
            slug = re.sub(r"[^\w\- ]", "", text).replace(" ", "-")
            number = 0
            while (slug if number == 0 else f"{slug}-{number}") in found:
                number += 1
            found.add(slug if number == 0 else f"{slug}-{number}")
    return found


def dead_links():
    """The links of the repository's Markdown files that GitHub cannot follow, one line for each."""
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "*.md"], cwd=ROOT, capture_output=True,
                            text=True, check=True)
    dead = []
    for page in listed.stdout.splitlines():
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            continue
        for number, line in enumerate(prose(path), 1):
            for link in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"`[^`]*`", "", line)):
                if re.match(r"[a-z]+:", link):
                    continue
                name, _, anchor = link.partition("#")
                target = os.path.normpath(os.path.join(os.path.dirname(path), name)) if name else path
                if not os.path.exists(target):
                    dead.append(f"{page}:{number}: {link}: there is no such file")
                elif anchor and target.endswith(".md") and anchor not in anchors(target):
                    dead.append(f"{page}:{number}: {link}: there is no such heading")
    return dead


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ceesafec", default="ceesafec")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("pages", nargs="*")
    args = parser.parse_args()
    pages = args.pages or [os.path.join(ROOT, "README.md")] + sorted(glob.glob(os.path.join(GUIDE, "*.md"))) + [AGENTS]
    todo = [(os.path.abspath(page), *example) for page in pages for example in examples(page)]
    work = tempfile.mkdtemp(prefix="ceeui-guide-")
    dead = [] if args.pages else dead_links()
    for link in dead:
        print(f"DEAD LINK {link}")
    failed = len(dead)
    skipped = 0
    try:
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            results = list(pool.map(lambda e: check(args.ceesafec, work, *e), todo))
        for page, start, kind, errors in results:
            if kind == "skip":
                skipped += 1
            elif errors:
                failed += 1
                print(f"FAIL {os.path.relpath(page, ROOT)}:{start} ({kind})\n{errors}\n")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"guide_check: {len(pages)} pages, {len(todo)} examples ({skipped} skipped): {failed} problems")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
