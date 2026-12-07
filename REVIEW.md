# Preview and acceptance

The only published content is an **illustrative, synthetic** example assembled from the offline template. It contains no production payloads, sensitive identifiers, or internal links. The player runs without a server or external requests. Its playback is a presentation, not a live API call.

## Before merge

Open the PR's **Player acceptance** run. Download **player-offline-preview**, unzip it and open `index.html`. The **player-screenshots** artifact shows the same player at 1440×900 and 1920×1080. The HTML artifact is interactive. The screenshots are not.

Try **Complex feature** for the grouped scenario picker, step-by-step decisions and changed fields, **Mapping only** to compare inputs and expressions with the same public shape, or **Reordered and removed operations** to inspect both revision sequences.

## GitHub Pages after review

Set **Settings → Pages → Build and deployment → Source → GitHub Actions**. The Pages workflow publishes on pushes to `master` or when manually run on `master`; PR builds create artifacts and never deploy. After deployment, use the URL shown in the Pages settings or the workflow deployment.

## Repeat the checks

- `node tests/fixtures.cjs` validates the contract, embedded JSON, references, comparison ordering and deduplication.
- `node tests/fixtures.cjs --pages /tmp/backend-demo-example` produces the interactive example.
- With Python Playwright and Chromium installed, `python tests/browser.py` opens the real offline entry point. Set `CHROME_EXECUTABLE` for a specific Chromium binary and `DEMO_SCREENSHOTS` for a different output directory.

Visual acceptance requires inspecting the screenshot results as well as running interaction assertions. The default Pages example excludes the 100-step stress fixture; acceptance tests exercise it separately.
