# Palettes

One JSON per theme: `src/palettes/<id>.json` (file name must equal `id`). Files starting with `_` are ignored.

```json
{
  "id": "antigravity",
  "name": "Antigravity",
  "appearance": "dark",
  "canvas": "#070708",
  "accent": "#2f71e3",
  "colors":   { "...all 61 roles (base appearance)..." },
  "variants": { "light": { "...all 61 roles..." } },
  "syntax":   { "dark": { "keyword": { "color": "#..." } }, "light": {} },
  "css_modules": ["base", "icons", "windows", "linux"]
}
```

Required roles are listed in `THEME_COLOR_ROLES` in `scripts/build.py`. `variants` holds the *other* appearance only. Contrast is checked against `codeBackground`/`canvas` etc. and reported in `dist/contrast-report.md`.
