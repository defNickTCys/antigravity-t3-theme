# Third-Party Notices

This repository is licensed under the MIT License (`LICENSE`), and incorporates or optionally installs the following third-party open-source assets:

## Google Material Symbols (Regular, weight 400)

- **Source:** [google/material-design-icons](https://github.com/google/material-design-icons) (Material Symbols Regular, weight 400; fetched via Iconify `material-symbols` dataset in `scripts/generate_icons.py`)
- **Files:** `src/styles/icons.css` (and compiled into `dist/*.t3-theme.json` / `dist/env/*.json`)
- **Modifications:** Upstream SVG glyph paths were converted into inline `data:image/svg+xml` CSS `mask-image` declarations by `scripts/generate_icons.py` so glyphs paint via `currentColor` without external runtime URLs.
- **License:** Apache License, Version 2.0 (`Apache-2.0`) — full license text bundled in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)
- **Copyright:** Copyright Google LLC

Licensed under the Apache License, Version 2.0 (the "License"); you may not use these files except in compliance with the License. You may obtain a copy of the License in [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt) or at:

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.

## Optional Local Fonts (installed on demand by user scripts)

Not bundled in this repository; downloaded directly from Google Fonts by `scripts/install_fonts.ps1` / `scripts/install_fonts.sh` if the user chooses to run them:

- **Google Sans Flex** — SIL Open Font License, Version 1.1 (`OFL-1.1`), Copyright 2015 The Google Sans Flex Authors (`https://github.com/googlefonts/googlesans-flex`).
- **Google Sans Code** — SIL Open Font License, Version 1.1 (`OFL-1.1`), Copyright 2025 The Google Sans Code Project Authors (`https://github.com/googlefonts/googlesans-code`).
