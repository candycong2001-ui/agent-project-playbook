#!/usr/bin/env python3
"""Activate the stable user-level meminit command and Codex bootstrap Skill."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import tempfile
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[1]
SCOUT_NAME = "reference-first-project-scout"


def add_scout_route(existing: str, canonical: str) -> str:
    if SCOUT_NAME in existing:
        return existing
    route = next(line for line in canonical.splitlines() if f"`{SCOUT_NAME}`" in line)
    heading = "## Skill 路由\n\n"
    if heading in existing:
        return existing.replace(heading, f"{heading}{route}\n", 1)
    return f"{existing.rstrip()}\n\n## Skill 路由\n\n{route}\n"


def plan_link(target: Path, source: Path, repair: bool) -> str:
    if target.is_symlink():
        if target.resolve() == source:
            return "keep"
        try:
            target.stat()
        except FileNotFoundError:
            if repair and target.readlink().parts[-2:] == source.parts[-2:]:
                return "repair"
            raise ValueError(
                f"broken link: {target}. Review the target before using --repair-broken-links"
            ) from None
    elif not os.path.lexists(target):
        return "install"
    raise ValueError(f"destination already exists; review it manually: {target}")


def apply_link(target: Path, source: Path, action: str) -> None:
    if action == "keep":
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if action == "install":
        target.symlink_to(source, target_is_directory=source.is_dir())
        return
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        replacement = Path(folder) / target.name
        replacement.symlink_to(source, target_is_directory=source.is_dir())
        replacement.replace(target)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Point user-level bootstrap entry files at one stable Playbook checkout."
    )
    parser.add_argument("--playbook-root", type=Path, default=SOURCE_ROOT)
    parser.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    parser.add_argument(
        "--with-global-agents",
        action="store_true",
        help="Install the canonical thin router only if ~/.codex/AGENTS.md is absent.",
    )
    parser.add_argument(
        "--with-reference-scout",
        action="store_true",
        help="Also link the reference Scout Skill and add its route to existing global AGENTS.",
    )
    parser.add_argument(
        "--repair-broken-links",
        action="store_true",
        help="Allow relinking missing bin/meminit and selected skills/Scout targets.",
    )
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    root = args.playbook_root.expanduser().resolve()
    home = args.home.expanduser().resolve()
    source_command = root / "bin" / "meminit"
    source_skill = root / "adapters" / "codex" / "new-project-memory-bootstrap" / "SKILL.md"
    source_global_agents = root / "adapters" / "codex" / "global-AGENTS.zh-CN.md"
    source_scout = root / "skills" / SCOUT_NAME
    required = [source_command, source_skill]
    if args.with_global_agents or args.with_reference_scout:
        required.append(source_global_agents)
    if args.with_reference_scout:
        required.extend(
            source_scout / relative
            for relative in ("SKILL.md", "references/deeper-review.md", "agents/openai.yaml")
        )
    if any(not path.is_file() for path in required):
        parser.error(f"Playbook entry files are missing under {root}")

    command_target = home / ".local" / "bin" / "meminit"
    skill_target = home / ".agents" / "skills" / "new-project-memory-bootstrap" / "SKILL.md"
    global_agents_target = home / ".codex" / "AGENTS.md"
    scout_target = home / ".agents" / "skills" / SCOUT_NAME
    links = [(command_target, source_command)]
    if args.with_reference_scout:
        links.append((scout_target, source_scout))
    try:
        plan = [(dst, src, plan_link(dst, src, args.repair_broken_links)) for dst, src in links]
    except (ValueError, RuntimeError, OSError) as error:
        parser.error(str(error))
    if skill_target.is_symlink() or (os.path.lexists(skill_target) and not skill_target.is_file()):
        parser.error(f"bootstrap Skill is not a regular file: {skill_target}")
    if skill_target.parent.is_symlink() or (
        skill_target.parent.exists() and not skill_target.parent.is_dir()
    ):
        parser.error(f"bootstrap Skill directory conflict: {skill_target.parent}")
    if args.with_global_agents or args.with_reference_scout:
        if os.path.lexists(global_agents_target) and (
            global_agents_target.is_symlink() or not global_agents_target.is_file()
        ):
            parser.error(f"global AGENTS is not a regular file: {global_agents_target}")
    mode = "apply" if args.apply else "dry-run"
    print("# User Entry Activation")
    print(f"\n- playbook_root: `{root}`")
    print(f"- mode: `{mode}`")
    for dst, src, action in plan:
        print(f"- {action} {dst.name}: `{dst}` -> `{src}`")
    if skill_target.is_file():
        print(f"- preserve existing bootstrap_skill: `{skill_target}`")
        if skill_target.read_bytes() != source_skill.read_bytes():
            print("- bootstrap content differs; review template changes manually")
    else:
        print(f"- bootstrap_skill: `{skill_target}` <- `{source_skill}`")
    if args.with_global_agents:
        print(f"- global_agents: `{global_agents_target}` <- `{source_global_agents}`")
        if global_agents_target.is_file():
            print(
                "- existing global AGENTS will be preserved; merge other template changes manually"
            )
    if args.with_reference_scout:
        print("- global route: add only the Scout trigger; preserve all existing rules")

    if not args.apply:
        print("\nNo files were written. Rerun with `--apply` after this checkout is stable.")
        return 0

    for dst, src, action in plan:
        apply_link(dst, src, action)
    if not skill_target.exists():
        skill_target.parent.mkdir(parents=True, exist_ok=True)
        with skill_target.open("xb") as stream:
            stream.write(source_skill.read_bytes())
    if args.with_global_agents or args.with_reference_scout:
        source_text = source_global_agents.read_text(encoding="utf-8")
        if global_agents_target.is_file():
            before = global_agents_target.read_text(encoding="utf-8")
            after = add_scout_route(before, source_text) if args.with_reference_scout else before
            if after != before:
                stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                backup = home / ".codex" / "backups" / f"AGENTS.md.before-playbook-{stamp}"
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(global_agents_target, backup)
                global_agents_target.write_text(after, encoding="utf-8")
                print(f"- global_agents_backup: `{backup}`")
        elif args.with_global_agents:
            global_agents_target.parent.mkdir(parents=True, exist_ok=True)
            if not args.with_reference_scout and not (scout_target / "SKILL.md").is_file():
                source_text = "".join(
                    line for line in source_text.splitlines(keepends=True) if SCOUT_NAME not in line
                )
            global_agents_target.write_text(source_text, encoding="utf-8")
        else:
            print("- no global AGENTS exists; Scout remains discoverable through its description")
    print(
        "\nActivated. Existing personal files were preserved except for any requested Scout route."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
