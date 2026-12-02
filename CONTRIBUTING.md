# Contributing

Agents should also follow the [project instructions](AGENTS.md).

Use Python 3.10 or newer. The build, publisher and unittest suites use the Python standard library.

## Local workflow

1. Edit the palette roles in `src/palettes/` or the relevant module in `src/styles/`. See the [module order and ownership rules](docs/architecture.md).
2. Validate the source, run the regression tests and rebuild the checked-in artifacts.

   ```powershell
   python -I -X utf8 scripts/build.py --check --strict
   python -I -X utf8 -m unittest discover -s tests -v
   python -I -X utf8 scripts/build.py --strict
   ```

3. Import a `dist/*.t3-theme.json` bundle in Settings → Appearance, or publish the environment themes and select the desired theme in T3 Code.

   ```powershell
   python -I -X utf8 scripts/publish_local.py --theme antigravity
   python -I -X utf8 scripts/publish_local.py --theme antigravity-high-contrast
   ```

The publisher accepts `--dry-run` to validate and show the destination. Use `--set` when publishing to the default theme directory and you also want to activate the theme. Include regenerated bundles and the contrast report when source edits change them.

## Icons and CSS safety

Regenerate the Material Symbols weight-400 masks with `python -I -X utf8 scripts/generate_icons.py`. This optional step fetches the icon data from Iconify. Changes to other modules use the existing generated icon file.

T3 Code limits the concatenated stylesheet to 100,000 UTF-16 code units, the same count that JavaScript reports with `.length`. The builder strips CSS comments and writes LF output. Keep `url()` values to `data:` URLs and local `#id` fragments. The build rejects `@import`, `image-set()`, `src()` and other URL targets. Keep the accessibility module last and review `dist/contrast-report.md` after changing focus, foreground or overlay colors.

## Visual verification

Check both palettes in Dark and Light. Compare surface and control treatments to Antigravity Onyx, and test keyboard focus with Windows forced colors and motion reduction enabled.

- Workspace and tabs. Open, resize, maximize and close the right panel. Check the single divider, tab selection, keyboard focus on title and close buttons, dragging, overflow navigation and caption-button clearance.
- Split controls and rows. Check Open In, preview and project-script splits, Thread Details repository disclosures, grouped toggles and composer context controls. Exercise hover, pressed, open and keyboard focus states.
- Search and overlays. Try sidebar and Settings search with results visible, thread find, picker and menu searches while loading, submenus, dialogs and lightboxes. Check one focus indicator per field and matching anchored and stacked toast frames.
- Chat and composer. Expand the composer over a scrollable timeline, add a context row or banner, then check the scrollbar cap and scroll-to-end control. Check inline code, tables, reasoning, file changes, approvals and Side Chat.
- Platform chrome. Check Windows caption and resize controls, and check non-Windows placements with and without Window Controls Overlay when available.
