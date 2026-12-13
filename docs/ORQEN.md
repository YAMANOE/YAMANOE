# ORQEN profile

The GitHub profile is one linked illustration. The project panels, the directory and the four buttons use separate links. The HTML stays in one paragraph with no spaces between adjacent anchors to keep the edges aligned. Each illustration has a text equivalent, an embedded SVG timeline and a reduced-motion view. The motion is declarative, without scripts.

## Rebuild the artwork

Use Python 3.11 or newer with numpy and fonttools[woff]. From this repository's root, point the builder at the deployed ORQEN portfolio assets directory containing team.webp, agents.webp and type.woff2.

```sh
python tools/sheet.py ../YAMANOE.github.io/assets
python -B -m unittest discover -s tools
```

Check the artwork on desktop and mobile. Publish any new SVG files before pointing the README at them. Keep project URLs and the project count in sync with the public portfolio. The four code links point to public repositories. Additional work remains in the portfolio directory.

## Update the court

The Agent Rally workflow uses the existing snake.yml path and the existing output branch. It reads GitHub's public calendar without account credentials. The court represents the most recent 365 days. Each tile uses the level GitHub assigned to that day. The score counts nonempty dates. The animation and activity data run independently.

```sh
python -B tools/activity.py /tmp/agent-rally.svg
```

The script applies the date range, score and court to the checked-in rally.svg template. Tests cover malformed, duplicated and stale data, leap years, missing template slots, and all-active or empty calendars. The workflow publishes only agent-rally.svg to output. A failed refresh leaves the last valid image and its date range visible. To refresh manually, run Agent Rally on main from the Actions tab. No additional token is needed.

## Artwork

The portrait and sprites come from the ORQEN portfolio. The lettering uses Inter Tight. tools/marks.json includes the original sixteen technology paths and additional marks from [Simple Icons](https://github.com/simple-icons/simple-icons) for Qdrant, Redis, Claude, Git, Jupyter and GitHub Actions. The Three.js and PostGIS pictograms are drawn in compose.py. Brand marks belong to their respective owners.
