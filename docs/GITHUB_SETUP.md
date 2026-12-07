# GitHub setup — GeoDoctor AI (public plugin repo)

Precise steps to connect this local folder to the existing empty GitHub repository.

**Remote (already created):** https://github.com/Mojtaba-App/geodoctor-ai  
**Visibility:** public  
**Local path:** QGIS plugins folder `geodoctor_ai`  
**Account (verified on this machine via `gh`):** `Mojtaba-App`

Do **not** put website/server code, `.env` values, merchant IDs, or tokens in this repository.

---

## 0. Prerequisites

In PowerShell:

```powershell
git --version
gh --version
gh auth status
```

Expected:

- Git installed
- `gh` logged in to `Mojtaba-App`
- Token scopes include `repo`

If `gh` is not logged in:

```powershell
gh auth login
```

Choose GitHub.com → HTTPS → login with browser (or paste a token with `repo` scope).

---

## 1. Confirm local Git state

```powershell
cd "C:\Users\Mojtaba\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\geodoctor_ai"

git rev-parse --is-inside-work-tree
git status -sb
git remote -v
```

Expected at first connection:

- Inside a work tree: `true`
- Branch may be `master` with **no commits yet**
- No remotes listed (empty `git remote -v`)

If a wrong remote already exists:

```powershell
git remote -v
git remote remove origin
```

---

## 2. Confirm remote repository

```powershell
gh repo view Mojtaba-App/geodoctor-ai
```

Expected: public repo exists. It may still be empty (no default branch until the first push).

Optional check that it is empty:

```powershell
gh api repos/Mojtaba-App/geodoctor-ai/contents/
```

Empty repo returns HTTP 404 with message `This repository is empty.` — that is normal.

---

## 3. Files that must exist before the first commit

| File | Role |
|---|---|
| `.gitignore` | Blocks `__pycache__/`, `.env`, zips, IDE junk, secrets |
| `README.md` | GitHub landing page |
| `docs/GITHUB_SETUP.md` | This guide |
| `AGENTS.md` | Agent / project working rules |

**Never stage:**

- `.env` or `.env.*` with real values
- API keys, Zarinpal merchant IDs, tokens
- `__pycache__/`
- Release `.zip` packages
- Any private `web/` server code

Pre-commit secret check:

```powershell
git status
git diff --cached
Select-String -Path (git diff --cached --name-only) -Pattern "API_KEY|TOKEN|PASSWORD|SECRET|MERCHANT|ZARINPAL" -SimpleMatch -ErrorAction SilentlyContinue
```

---

## 4. First commit (local only)

Preferred default branch name for new GitHub repos: `main`.

If you are still on empty `master` with no commits:

```powershell
git branch -M main

git add .gitignore README.md docs/GITHUB_SETUP.md AGENTS.md
git add metadata.txt __init__.py icon.png
git add geodoctor_ai.py geodoctor_ai_dialog.py geodoctor_ai_dialog_base.ui
git add resources.py resources.qrc pb_tool.cfg Makefile pylintrc
git add help/ i18n/ scripts/ test/
git add README.txt README.html

git status
```

Review the staged list. Then:

```powershell
git commit -m "Initial public plugin repository scaffold."
```

On Windows PowerShell, a multi-line message alternative:

```powershell
git commit -m "Initial public plugin repository scaffold."
```

Do **not** use `--no-verify` unless you explicitly decide to bypass hooks.

---

## 5. Connect `origin` and push

HTTPS (matches current `gh` auth on this machine):

```powershell
git remote add origin https://github.com/Mojtaba-App/geodoctor-ai.git
git remote -v
git push -u origin main
```

SSH alternative (only if your SSH key is already added to GitHub):

```powershell
git remote add origin git@github.com:Mojtaba-App/geodoctor-ai.git
git push -u origin main
```

After a successful first push, GitHub sets `main` as the default branch.

Verify:

```powershell
gh repo view Mojtaba-App/geodoctor-ai --web
git status -sb
```

Expected: `## main...origin/main` and a clean working tree (or only intentional unstaged edits).

---

## 6. Recommended GitHub repository settings (manual in browser)

Open: https://github.com/Mojtaba-App/geodoctor-ai/settings

Suggested for the public plugin repo:

1. **General → Features:** enable Issues; Discussions optional.
2. **General → Pull Requests:** allow squash merge; consider disabling merge commits if you want a linear history.
3. **Branches → Branch protection** on `main` (optional but recommended later):
   - Require a pull request before merging
   - Do not allow force pushes
4. **Secrets:** do **not** store server `.env`, payment keys, or AI provider keys in this public repo’s Actions secrets unless a public CI workflow truly needs a non-sensitive test value.
5. **Danger zone:** keep the repo **Public**. Private server code belongs in a different repository.

Update description if needed:

```powershell
gh repo edit Mojtaba-App/geodoctor-ai --description "QGIS plugin for spatial data compliance checks against client specifications (GeoDoctor AI)."
```

---

## 7. Day-to-day sync commands

```powershell
cd "C:\Users\Mojtaba\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\geodoctor_ai"

git status -sb
git pull --ff-only
git add <files>
git commit -m "Describe why this change exists."
git push
```

Create a branch for non-trivial work:

```powershell
git checkout -b feature/short-name
git push -u origin feature/short-name
gh pr create --fill
```

---

## 8. Two-repository rule (important)

| Repository | Visibility | Contents |
|---|---|---|
| `Mojtaba-App/geodoctor-ai` | Public | QGIS plugin only |
| Website / API / payment / credits | Private (separate repo; create later) | `public/`, `app/`, DB, cron, `.env.example` |

Rules:

- The plugin talks to the server **only** over HTTPS API.
- Never copy private server files into this public repo.
- API contract source of truth will live at `docs/openapi.yaml` in this plugin repo (added in a later phase).

This workspace root currently **is** the public plugin Git repository. A future restructure may introduce sibling `plugin/` and `web/` folders as independent repos; until then, treat **this folder** as the public plugin repo.

---

## 9. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `remote origin already exists` | Remote was added before | `git remote remove origin` then add again |
| `failed to push some refs` | Remote is no longer empty / history diverged | `git fetch origin` then inspect; do **not** force-push unless you explicitly choose to |
| `Authentication failed` | HTTPS token / login expired | `gh auth login` then retry |
| `GH006: Protected branch` | Branch rules block direct push | Push a feature branch and open a PR |
| Large / secret file almost committed | Staging mistake | `git reset HEAD <file>` and strengthen `.gitignore` before commit |
| Wrong files under `__pycache__` | Cache not ignored | Confirm `.gitignore` includes `__pycache__/`; unstage with `git rm -r --cached __pycache__` |

---

## 10. Checklist before saying “GitHub is connected”

- [ ] `.gitignore` present and `__pycache__` / `.env` not staged
- [ ] `README.md` visible on the GitHub repo home page
- [ ] `origin` points to `https://github.com/Mojtaba-App/geodoctor-ai.git`
- [ ] Default branch is `main`
- [ ] First push succeeded
- [ ] No secrets in the commit history
- [ ] Issues URL matches `metadata.txt` tracker field

---

## 11. What this guide does **not** do

- Does not create the private web/server repository
- Does not configure Zarinpal, eNamad, or production hosting
- Does not claim CI, tests, or packaging commands that are not implemented yet
