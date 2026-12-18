# Devin Seen Review

VS Code / Devin Desktop extension that tracks which agent changes you
have read. The agent edits freely; you review afterwards, one full
file at a time, and mark hunks as seen.

## Model

- **Seen baseline**: a private git index per repository/worktree,
  `<git-dir>/devin-seen.index`, initialised from `HEAD`. The real
  staging area and working files are never touched.
- **Unread** = working tree vs the seen baseline, including new and
  deleted files (respects `.gitignore`).
- **Mark hunk seen** writes that hunk into the seen baseline; **mark
  file seen** stages the whole file into it. A later edit to a seen
  region shows up as unread again.
- Only git repositories that are workspace folders (or contain one)
  are tracked.
- **`.seeignore`**: a file with that name in any directory hides
  matching files from the unread list, with gitignore-style patterns
  relative to its own directory (`foldername/*`, `*.ext`, `!negation`,
  `# comments`). Files are found by walking from the changed file up
  to the repository root; deeper files override shallower ones. Empty
  `.seeignore` files have no effect.

## UI

- **Seen Review** activity bar view: unread files as a flat list or
  grouped by folder (toggle in the view title, remembered per
  workspace), with `+/−` counts and a badge. Click a file to open its
  review diff; the inline check marks the whole file seen.
  In tree mode, folder nodes have an inline **Mark Folder Seen**
  button (the repo node marks the whole repository).
- **Review diff**: seen baseline vs current file. Hover a change: the
  margin toolbar has the eye button **Mark Hunk Seen**, next to the
  built-in revert.
- Title bar: mark file seen, open next unread file (`Ctrl+Alt+U`).
- The review diff auto-saves its modified side after edits (including
  the built-in revert), so the file on disk always matches what you
  see.
- View menu: Mark Everything Seen, Reset Seen State To HEAD.
- Setting `devinSeen.defaultViewMode` (`list` default, or `tree`)
  picks the initial view mode. Toggling the mode in the view
  overrides it per workspace; workspaces where you never toggled
  follow the setting live.

## Install

No node/vsce needed:

```bash
python3 build_vsix.py
devin-desktop --install-extension togis.devin-seen-review-<version>.vsix
```

Newly installed extensions activate in the running window, no reload
or restart needed in practice (verified on Devin Desktop 3.17.21).
Agent-driven setup: see `skills/seen-review-setup/SKILL.md`.

### Required configuration

- The margin button uses the proposed API
  `contribDiffEditorGutterToolBarMenus`. Production builds only allow
  it when the app is started with
  `--enable-proposed-api togis.devin-seen-review`; to make it
  permanent add to `~/.devin/argv.json`:
  `"enable-proposed-api": ["togis.devin-seen-review"]`. A full app
  restart is the fallback if the margin button does not appear — in
  practice it activates without one.
- User settings:

  ```json
  "diffEditor.renderGutterMenu": true,
  "diffEditor.renderSideBySide": false,
  "diffEditor.hideUnchangedRegions.enabled": false,
  "diffEditor.hideOriginalLineNumbers": true
  ```

  `renderGutterMenu` defaults to off in the Devin Agents window; the
  next two give the single-column, full-file review; the last one drops
  the baseline line-number column so only the real file's remain.

### Conflicting extensions

- **ChangeLens** (`ragentis.changelens`): its `changelens.decorateEditor`
  paints every line pending in ChangeLens's own baseline green in
  regular editors, including the right side of the review diff, so
  seen lines still look unread. Set
  `"changelens.decorateEditor": false` (or disable ChangeLens).

## Devin Desktop findings

- **Agents mode** renders its own web UI. Any VS Code editor that is
  not a plain workspace text file (diffs, webviews) hands over to IDE
  mode automatically. Sidebar views also live in IDE mode only.
  Editors in a floating editor window are exempt from that hand-off,
  but reviewing in IDE mode is the chosen workflow.
- Devin's own Changes pane ("Since last seen") tracks a single
  timestamp per session and cannot be extended by extensions; this
  extension complements it with per-hunk seen state.
- The proposed API may change with Devin/VS Code updates. Fallback if
  it disappears: a CodeLens "Seen" line above each hunk
  (`diffEditor.codeLens: true`).
