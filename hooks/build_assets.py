"""
Stages files from the sibling product repository into the docs tree so
MkDocs can publish them.

TouchPilot's docs site lives in its own repository. Selected Markdown files
are imported from `touchpilot/touchpilot` at build time:

  - `touchpilot/docs/*.md`                 -> `docs/<name>.md`
  - `touchpilot/app/src/main/assets/skills/*/SKILL.md`
                                            -> `docs/skills/bundled/<id>.md`
  - `touchpilot/{VISION,CONTRIBUTING,SECURITY}.md` and `LICENSE`
                                            -> `docs/internal/`

Source directory is controlled by the `TOUCHPILOT_REPO_DIR` env var. Defaults
to `../touchpilot` (the sibling directory used during local development).

Usage:

    py -m hooks.build_assets                # use default ../touchpilot
    TOUCHPILOT_REPO_DIR=/abs/path py -m hooks.build_assets
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
DOCS_DIR = REPO_ROOT / "docs"
SKILLS_DST = DOCS_DIR / "skills" / "bundled"
INTERNAL_DST = DOCS_DIR / "internal"

ROOT_FILES = [
    ("VISION.md", "VISION.md"),
    ("CONTRIBUTING.md", "CONTRIBUTING.md"),
    ("SECURITY.md", "SECURITY.md"),
    ("LICENSE", "LICENSE"),
]


def resolve_source() -> Path:
    env = os.environ.get("TOUCHPILOT_REPO_DIR")
    if env:
        return Path(env).resolve()
    candidate = (REPO_ROOT.parent / "touchpilot").resolve()
    if (candidate / "app" / "src" / "main" / "assets" / "skills").exists():
        return candidate
    raise SystemExit(
        "Could not locate the touchpilot product repo.\n"
        f"  Expected sibling: {candidate}\n"
        f"  Set TOUCHPILOT_REPO_DIR to its absolute path."
    )


def clean(dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)


def stage_product_docs(src_root: Path) -> None:
    src = src_root / "docs"
    if not src.exists():
        print(f"  skip missing: {src}")
        return
    for md in sorted(src.glob("*.md")):
        dst = DOCS_DIR / md.name
        shutil.copy2(md, dst)
        print(f"  staged: {md.relative_to(src_root)} -> docs/{md.name}")


def stage_skills(src_root: Path) -> None:
    src = src_root / "app" / "src" / "main" / "assets" / "skills"
    if not src.exists():
        print(f"  skip missing: {src}")
        return
    clean(SKILLS_DST)
    for skill_dir in sorted(src.iterdir()):
        if not skill_dir.is_dir():
            continue
        src_file = skill_dir / "SKILL.md"
        if not src_file.is_file():
            continue
        dst = SKILLS_DST / f"{skill_dir.name}.md"
        shutil.copy2(src_file, dst)
        print(f"  staged: {src_file.relative_to(src_root)} -> docs/skills/bundled/{dst.name}")


def stage_root_files(src_root: Path) -> None:
    clean(INTERNAL_DST)
    for src_name, dst_name in ROOT_FILES:
        src = src_root / src_name
        if not src.exists():
            print(f"  skip missing: {src}")
            continue
        shutil.copy2(src, INTERNAL_DST / dst_name)
        print(f"  staged: {src.relative_to(src_root)} -> docs/internal/{dst_name}")


def main() -> None:
    src_root = resolve_source()
    print(f"Importing docs from: {src_root}")
    stage_product_docs(src_root)
    stage_skills(src_root)
    stage_root_files(src_root)
    print("Done.")


if __name__ == "__main__":
    main()