---
name: seen-review-setup
description: Use when setting up a machine/project for agent work in Devin Desktop, or when the user wants per-hunk "seen" review of agent changes — install and configure the Seen Review VS Code extension
---

# Seen Review setup (Devin Desktop)

This repository is the Seen Review VS Code extension (repo root = two
levels above this SKILL.md). It tracks which agent changes the user
has read: unread files in a **Seen Review** activity-bar view, one
full-file inline review diff per file, an eye button per hunk in the
diff margin. Model, UI and Devin findings: the repo `README.md`.

It is installed once per Devin Desktop install, not per project.

## Scope rules

- Configure ONLY the Devin Desktop instance the user works in. Other
  installs (e.g. a Devin Next fallback with `~/.devin-next`) are off
  limits unless the user names them.
- `argv.json` and `settings.json` are JSONC with comments: edit them
  with the edit tool, never rewrite them with a script or `json.dump`.
- Never restart the app or the window yourself. The edit tool's
  approval prompt is sufficient approval for the config edits below.

## Check

1. Locate the CLI: `command -v devin-desktop`, else
   `<install>/bin/devin-desktop` (ask the user for the install path).
2. `devin-desktop --list-extensions --show-versions | grep togis.devin-seen-review || true`
   (grep exits 1 when absent — that is the "not installed" case, not
   an error) and compare with `"version"` in the repo `package.json`.
   Missing or older → install. Same version → only verify the
   configuration below.

## Install

No node/vsce needed:

```bash
python3 <repo>/build_vsix.py
devin-desktop --install-extension <repo>/togis.devin-seen-review-<version>.vsix
```

No reload or restart is needed at this point: newly installed
extensions activate in the running window (verified on Desktop
3.17.21 — the extension and its proposed-API margin button worked
immediately, with the argv.json edit below applied while the app was
running). If verification later shows the eye button missing, a full
app restart is the fallback.

## Configure

1. **Proposed API** (the margin eye button). Production builds only
   allow it per launch flag. Add to `~/.devin/argv.json` (data folder
   = `dataFolderName` in the install's `resources/app/product.json`):
   `"enable-proposed-api": ["togis.devin-seen-review"]`.
   Insert it as a top-level key among the existing ones, preserving
   the file's comments and formatting. Editing this file with the
   edit tool IS the user approval step — do not ask separately.
   Note: do not pass `--enable-proposed-api` to a second launch of a
   running instance, it is ignored; the argv.json entry is the
   permanent mechanism.
2. **User settings** (`~/.config/Devin/User/settings.json`):

   ```json
   "diffEditor.renderGutterMenu": true,
   "diffEditor.renderSideBySide": false,
   "diffEditor.hideUnchangedRegions.enabled": false,
   "diffEditor.hideOriginalLineNumbers": true
   ```

   `renderGutterMenu` defaults to off in the Devin Agents window,
   without it no margin buttons appear at all.
3. **Conflicts**: if ChangeLens (`ragentis.changelens`) is installed,
   set `"changelens.decorateEditor": false`, its own-baseline
   highlighting paints the review diff and makes seen lines look
   unread.

## Verify (user-side)

The agent cannot see the editor UI; hand these steps to the user:

1. IDE mode → Seen Review view lists uncommitted changes of the
   workspace git repos (baseline starts at `HEAD`; "Mark Everything
   Seen" in the view menu for a clean start).
2. Click a file → inline diff; hover a change → eye "Mark Hunk Seen"
   in the margin toolbar; the hunk loses its colours.
3. No eye button → check the argv flag took effect: the extension
   host log (`~/.config/Devin/logs/<latest>/window*/exthost/exthost.log`)
   says `CANNOT USE these API proposals` when it did not.

## `.seeignore` — hiding noise files

Any directory in a repo may carry a `.seeignore` file with
gitignore-style patterns, relative to its own directory:

```
foldername/*
*.ext
!exception.ext    # negation, # comments
```

- Lookup walks from each changed file's folder up to the repository
  root; a repo-root `.seeignore` covers everything, deeper files
  override shallower ones (last matching pattern wins).
- Empty `.seeignore` files have no effect. The files themselves still
  show as unread, they are project files.
- Known deviation from gitignore: `**` requires at least one path
  segment (`a/**/b` does not match `a/b`).
- Typical use: generated/binary churn you never review
  (`*.import`, `*.glb`, `*.bbmodel` in Godot projects) — put those at
  the repo root; folder-specific noise (archived catalog entries)
  gets its own file in that folder.
- Changes to `.seeignore` files invalidate the ignore cache
  automatically; the next scan or Refresh picks them up.
- Editing `.seeignore` files uses the normal edit/write tools, no
  special procedure.

## Known behavior

- Agents mode hands any diff/webview editor over to IDE mode; review
  happens in IDE mode by design.
- The seen baseline is `<git-dir>/devin-seen.index` per repo/worktree;
  deleting it resets the seen state to `HEAD`.
