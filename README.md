# TouchPilot Docs

Public documentation site for [TouchPilot](https://github.com/touchpilot/touchpilot),
built with [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) and
auto-deployed to GitHub Pages.

This repository is intentionally separate from the product code. The build
process pulls selected Markdown files (architecture docs, skill definitions,
top-level project files) from `touchpilot/touchpilot` at build time so the docs
site can be rebuilt without touching the product repo.

## Repository layout

```
.
├── mkdocs.yml                     # MkDocs configuration
├── requirements-docs.txt          # Python dependencies for MkDocs Material
├── docs/                          # Site content (what gets published)
│   ├── index.md                   # Landing page
│   ├── install.md                 # Install / sideload guide
│   ├── safety.md                  # Safety & permissions model
│   ├── skills/index.md            # Bundled skills directory
│   ├── SKILLS.md, ARCHITECTURE.md, ...  # Pulled from touchpilot/docs/
│   ├── skills/bundled/*.md        # Pulled from touchpilot/app/.../skills/
│   └── internal/                  # Pulled from touchpilot root (VISION, etc.)
├── hooks/build_assets.py          # Staging script: copies files from ../touchpilot
└── .github/workflows/docs.yml     # CI: checkout touchpilot, stage, build, deploy
```

## Local development

You need Python 3.10+ on your PATH.

```bash
# 1. Install MkDocs Material
python -m pip install -r requirements-docs.txt

# 2. Make sure the product repo is checked out as a sibling
#    (so hooks/build_assets.py can read from ../touchpilot)
ls ../touchpilot                  # should list app/, docs/, etc.

# 3. Stage the imported files into docs/
python -m hooks.build_assets

# 4. Serve the site locally with live reload
python -m mkdocs serve
```

Open <http://127.0.0.1:8000/> and edit any Markdown file under `docs/` — the
page reloads automatically.

To do a one-shot strict build (matches CI):

```bash
python -m hooks.build_assets
python -m mkdocs build --strict
```

The static site is written to `site/`.

## How the build imports files

`hooks/build_assets.py` reads from `../touchpilot` (the product repo) and
copies selected files into this repo's `docs/` tree:

- `touchpilot/docs/*.md` → `docs/<name>.md`
- `touchpilot/app/src/main/assets/skills/*/SKILL.md` → `docs/skills/bundled/<id>.md`
- `touchpilot/{VISION,CONTRIBUTING,SECURITY}.md`, `LICENSE` → `docs/internal/`

The CI workflow checks out both repos side by side, runs the same hook, and
publishes the result.

## Deployment

CI is configured in `.github/workflows/docs.yml`:

- Triggered on push to `main` and on pull requests targeting `main`.
- Checks out `touchpilot/touchpilot` next to this repo (`../touchpilot`).
- Runs `python -m hooks.build_assets` to stage imported files.
- Runs `mkdocs build --strict`.
- On push to `main`, deploys `site/` to GitHub Pages via `actions/deploy-pages`.

Pages settings (set once in GitHub UI):

1. Go to **Settings → Pages** for this repository.
2. Source: **GitHub Actions**.
3. After the first successful deploy the site is live at the URL shown in the
   workflow run output.

## Custom domain

To serve the site at `https://touchpilot.dev/`:

1. Add a file `docs/CNAME` containing the bare domain: `touchpilot.dev`.
2. Configure DNS for the domain to point at GitHub Pages
   (see <https://docs.github.com/en/pages/configuring-a-custom-domain>).
3. Enable **Enforce HTTPS** in **Settings → Pages**.

## License

Documentation in this repository is released under the same MIT license as the
TouchPilot product. See [`docs/internal/LICENSE`](docs/internal/LICENSE).