#!/usr/bin/env python3
"""Consistency checks for the refract repository itself.

Refract ships instructions, not code, so these checks look for the mistakes
that have shipped before: a README pin that names the wrong release, a
placeholder nobody fills, a platform file nothing points at, a hook command
that breaks on an unusual test command. Run from the repository root:

    python3 checks/lint.py
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"(?<!\$)\{\{([A-Z][A-Z0-9_]*)\}\}")
problems = []


def problem(message):
    problems.append(message)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def front_matter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def check_skills():
    names = sorted(p.name for p in (ROOT / "content/skills").iterdir() if p.is_dir())
    for name in names:
        fields = front_matter(read(f"content/skills/{name}/SKILL.md"))
        if fields is None:
            problem(f"content/skills/{name}/SKILL.md: no front matter")
            continue
        if fields.get("name") != name:
            problem(f"content/skills/{name}/SKILL.md: name is {fields.get('name')!r}, folder is {name!r}")
        if not fields.get("description"):
            problem(f"content/skills/{name}/SKILL.md: empty description")
    row = next((l for l in read("README.md").splitlines() if l.startswith("| `.agents/skills/` |")), "")
    listed = sorted(re.findall(r"`([a-z0-9-]+)`", row.split("|")[2])) if row else []
    if listed != names:
        problem(f"README.md: skill list {listed} does not match content/skills {names}")


def check_release_pins():
    pins = set(re.findall(r"refract at tag (v\d+\.\d+\.\d+)", read("README.md")))
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", read("CHANGELOG.md"), re.M)
    if len(pins) != 1:
        problem(f"README.md: quick-start prompts pin different tags: {sorted(pins)}")
    elif released and pins != {f"v{released[0]}"}:
        problem(f"README.md: prompts pin {pins.pop()}, newest CHANGELOG release is v{released[0]}")
    migrations = re.findall(r"^## (\S+)", read("MIGRATIONS.md"), re.M)
    for heading in migrations:
        if re.fullmatch(r"\d+\.\d+\.\d+", heading) and heading not in released:
            problem(f"MIGRATIONS.md: section {heading} has no CHANGELOG release")
    # Update mode applies an "Unreleased" migration section only to untagged sources, so a
    # release that leaves its migrations there would skip every one of them on upgrade.
    unreleased_changes = re.search(r"^## \[Unreleased\]\n(.*?)^## \[", read("CHANGELOG.md"), re.S | re.M)
    unreleased_migrations = re.search(r"^## Unreleased\n(.*?)(?=^## |\Z)", read("MIGRATIONS.md"), re.S | re.M)
    if unreleased_migrations and re.search(r"^- ", unreleased_migrations.group(1), re.M) and not (
        unreleased_changes and re.search(r"^- ", unreleased_changes.group(1), re.M)
    ):
        problem("MIGRATIONS.md: `## Unreleased` has items but CHANGELOG has no unreleased changes; rename it to the released version")


def placeholder_sources():
    for base in ("content", "fragments", "platforms"):
        for path in sorted((ROOT / base).rglob("*")):
            if path.is_file() and (base != "platforms" or path.parent != ROOT / "platforms"):
                yield path


def check_placeholders():
    bootstrap = read("BOOTSTRAP.md") + read("platforms/opencode.md")
    for path in placeholder_sources():
        for name in sorted(set(PLACEHOLDER.findall(path.read_text(encoding="utf-8")))):
            if name not in bootstrap:
                problem(f"{path.relative_to(ROOT)}: placeholder {{{{{name}}}}} is never defined")


def check_platform_files():
    for folder in sorted(p for p in (ROOT / "platforms").iterdir() if p.is_dir()):
        note = read(f"platforms/{folder.name}.md")
        for path in sorted(folder.iterdir()):
            ref = f"platforms/{folder.name}/{path.name}"
            if ref not in note:
                problem(f"{ref}: not referenced from platforms/{folder.name}.md")
        for ref in sorted(set(re.findall(r"`(platforms/[a-z]+/[^`]+)`", note))):
            if not (ROOT / ref).is_file():
                problem(f"platforms/{folder.name}.md: references {ref}, which does not exist")
    agents = {}
    for folder in sorted(p for p in (ROOT / "platforms").iterdir() if p.is_dir()):
        agents[folder.name] = sorted(p.stem for p in folder.iterdir() if p.stem.endswith("-reviewer"))
    if len({tuple(names) for names in agents.values()}) > 1:
        problem(f"platforms/*/: platforms ship different subagents: {agents}")


def check_platform_notes():
    """Each platform note must end in one support row with the same ten columns."""
    for note in sorted(n for n in (ROOT / "platforms").glob("*.md") if not n.name.startswith(".")):
        lines = note.read_text(encoding="utf-8").splitlines()
        try:
            start = lines.index("## Support row")
        except ValueError:
            problem(f"platforms/{note.name}: no `## Support row`")
            continue
        rows = []
        for line in lines[start + 1:]:
            if line.startswith("## "):
                break
            if line.startswith("|"):
                rows.append(line)
        if len(rows) != 1:
            problem(f"platforms/{note.name}: support row must be exactly one table row")
            continue
        cells = [cell.strip() for cell in rows[0].strip().strip("|").split("|")]
        if len(cells) != 10:
            problem(f"platforms/{note.name}: support row has {len(cells)} columns, expected 10")
        if not cells[0]:
            problem(f"platforms/{note.name}: support row has an empty platform cell")


def check_neutral_core():
    banned = re.compile(r"mcp__|Task tool|\.claude/|\.codex/|\.opencode/|\.omp/|\.freehand/")
    for path in sorted((ROOT / "content").rglob("*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if rel == "content/skills/process-check/SKILL.md":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if banned.search(line):
                problem(f"{rel}:{number}: platform-specific text in the portable core")


def fill_script():
    match = re.search(r"<<'PY'\n(.*?)\nPY\n```", read("BOOTSTRAP.md"), re.S)
    if not match:
        problem("BOOTSTRAP.md: fill script not found")
        return None
    return match.group(1)


SAMPLE_TEST = 'npm run lint; npm test -- --grep "a/b & c" # quick'


def check_render(script, tmp):
    facts = {
        "PROJECT_NAME": "demo", "PROJECT_DESCRIPTION": "A demo & test / project",
        "LANGUAGES": "TypeScript", "BUILD_COMMAND": "npm run build", "TEST_COMMAND": SAMPLE_TEST,
        "RUN_COMMAND": "Not configured", "DEFAULT_BRANCH": "main", "GENERATED_VERSION": "v0.0.0",
        "TEST_COMMAND_JSON": json.dumps(SAMPLE_TEST), "TICKET_PREFIX": "DEMO",
        "TICKET_POLICY": "Task identifiers use the `DEMO-<number>` convention.",
        "TICKET_LIFECYCLE": None, "PLATFORM_TABLE": "| Platform |\n|---|",
        "SKILL_NAME": "docs-check", "SKILL_DESCRIPTION_JSON": json.dumps('Check "docs" & ADRs'),
    }
    facts_path = tmp / "facts.json"
    facts_path.write_text(json.dumps(facts), encoding="utf-8")
    script_path = tmp / "fill.py"
    script_path.write_text(script, encoding="utf-8")
    out = tmp / "out"
    for source in placeholder_sources():
        target = out / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-I", script_path, source, target, facts_path], check=True)
        text = target.read_text(encoding="utf-8")
        left = PLACEHOLDER.findall(text)
        if left:
            problem(f"{source.relative_to(ROOT)}: placeholders left after filling: {sorted(set(left))}")
        if not PLACEHOLDER.search(source.read_text(encoding="utf-8")) and target.read_bytes() != source.read_bytes():
            problem(f"{source.relative_to(ROOT)}: fill script changed a file that has no placeholders")
        if target.suffix == ".toml":
            try:
                tomllib.loads(text)
            except tomllib.TOMLDecodeError as error:
                problem(f"{source.relative_to(ROOT)}: TOML does not parse after filling: {error}")
    process = (out / "content/docs/DEVELOPMENT_PROCESS.md").read_text(encoding="utf-8")
    if "TICKET_LIFECYCLE" in process or "Ticket lifecycle" in process:
        problem("fill script: a null value did not delete the placeholder's line")
    return out


def check_stop_hooks(out):
    # The hook goes into JSON config through a serializer; test the command as it comes back out.
    cases = [
        ("true", "{}", False), ("false", "{}", True), ("exit 3", "{}", True),
        ("true # comment", "{}", False), ("false # comment", "{}", True),
        ("true; false", "{}", True), ("false || true", "{}", False),
        ("echo noise; exit 4", "{}", True), ("false", '{"stop_hook_active": true}', False),
    ]
    for platform in ("claude", "codex"):
        template = (ROOT / f"platforms/{platform}/stop-hook.sh").read_text(encoding="utf-8")
        for test_command, stdin, should_block in cases:
            command = template.replace("{{TEST_COMMAND}}", test_command).rstrip("\n")
            command = json.loads(json.dumps({"command": command}))["command"]
            result = subprocess.run(["sh", "-c", command], input=stdin, capture_output=True, text=True, cwd=out)
            blocked = '"decision":"block"' in result.stdout
            if result.returncode != 0 or blocked != should_block or (not blocked and result.stdout.strip()):
                problem(
                    f"platforms/{platform}/stop-hook.sh with {test_command!r} and {stdin}: "
                    f"exit {result.returncode}, output {result.stdout.strip()!r}, expected "
                    f"{'block' if should_block else 'silent pass'}"
                )


def main():
    check_skills()
    check_release_pins()
    check_placeholders()
    check_platform_files()
    check_platform_notes()
    check_neutral_core()
    script = fill_script()
    if script:
        with tempfile.TemporaryDirectory() as tmp:
            out = check_render(script, pathlib.Path(tmp))
            check_stop_hooks(out)
    for message in problems:
        print(f"FAIL {message}")
    print(f"lint: {'PASS' if not problems else f'FAIL ({len(problems)} problems)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
