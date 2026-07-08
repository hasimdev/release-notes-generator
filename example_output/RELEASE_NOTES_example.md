# Release Notes — v2.4.0

## Features
- Added a dark mode toggle, so you can switch between light and dark themes from Settings > Appearance.
- You can now select multiple projects and archive them in a single action.

## Fixes
- Fixed a crash that occurred when exporting a CSV report with no data rows.

## Breaking Changes
- The legacy `/api/v1/export` endpoint has been removed. Please migrate to `/api/v2/export`.

## Other Improvements
- Dashboard load times are up to 40% faster thanks to lazy-loading of below-the-fold widgets.

---
*Generated from 5 merged pull requests (3 filtered out as internal-only: a dependency bump, an internal auth refactor, and a CI image update).*
*This is an example output from `demo_with_sample_data.py`'s prompt, showing the expected shape of a real Claude API response — see README for how to run it against a live API key and real repo.*
