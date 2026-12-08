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
  "css_modules": ["00-tokens", "05-controls"]
}
```

Required roles are listed in `THEME_COLOR_ROLES` in `scripts/build.py`. `variants` holds the *other* appearance only. The optional `css_modules` list overrides the [default manifest](../../docs/architecture.md#css-module-order). The bundled `antigravity` palette inherits the default. The build writes UI, syntax and composited focus contrast to `dist/contrast-report.md`.
