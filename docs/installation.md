English | [Português (BR)](pt-BR/installation.md)

# Installation, CLI & Typography

[← README](../README.md)

## Import in T3 Code

On Desktop or Web, including [app.t3.codes](https://app.t3.codes), download either [Antigravity](../dist/antigravity.t3-theme.json) or [Antigravity High Contrast](../dist/antigravity-high-contrast.t3-theme.json). Open **Settings → Appearance → Add theme → Choose files** and select the file. **Create theme → Import** is another import route. The ThemeFile includes all 61 color roles per appearance, CSS and `syntax` highlighting.

## Install an environment theme from the CLI

`t3 theme set <file.json>` publishes and activates an environment theme in one atomic step (with locking and rollback). The environment mirror omits `syntax` according to the [T3 Code environment theme format](https://github.com/pingdotgg/t3code/blob/main/docs/user/appearance.md#environment-themes). Replace `antigravity` with `antigravity-high-contrast` for the High Contrast variant.

**Windows (PowerShell 7):**

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json" -OutFile "antigravity.json"
t3 theme set .\antigravity.json
```

**macOS / Linux (Bash):**

```bash
curl -fsSLO https://raw.githubusercontent.com/defNickTCys/antigravity-t3-theme/main/dist/env/antigravity.json
t3 theme set ./antigravity.json
```

To inspect or clear the environment default later, run `t3 theme show` or `t3 theme clear`.

## Publish from a local checkout

With Python 3.10 or newer, the publisher validates and atomically installs the environment theme:

```bash
python -I -X utf8 scripts/publish_local.py --theme antigravity
python -I -X utf8 scripts/publish_local.py --theme antigravity-high-contrast
```

Use `--dry-run` to validate and show the destination, or `--set` to also activate when publishing to the default directory. See [Contributing](../CONTRIBUTING.md) for build and validation commands.

## Shortcuts & recovery

- Open the theme picker: `Ctrl+Alt+A` on Windows/Linux or `Cmd+Option+A` on macOS.
- Cycle System / Light / Dark: `Ctrl+Alt+Shift+A` or `Cmd+Option+Shift+A` on macOS.
- Restore the default from a terminal: `t3 theme set t3-chat`.

## Optional typography

The theme does not globally override your configured fonts. For a closer Antigravity match, optionally install Google Sans Flex and Google Sans Code using the scripts, which download from a pinned Google Fonts commit and verify SHA-256 hashes:

```powershell
pwsh -File scripts/install_fonts.ps1
```

```bash
bash scripts/install_fonts.sh
```

In **Settings → Appearance → Typography**, set **Interface / Composer** to `Google Sans Flex` and **Code** to `Google Sans Code`; keep your preferred terminal font. Restart T3 Code if the fonts do not appear. The fonts are optional and are not bundled; see [third-party notices](../THIRD_PARTY_NOTICES.md).
