# Ruddler stories

Short stories you stand inside: headset, phone or screen. No build step. Meant for https://stories.ruddler.uk, served from a pinned commit of this branch by `worker/worker.js`.

`index.html` is the street, drawn from `shelf.json`. A house is a collection, a floor is a chapter, a window is a story.

## Curating
- Reorder, rename or regroup: edit `shelf.json`.
- A story with only a `title` is a dark window.
- To light one: add a folder with `index.html` and `window.svg` (4:5), then give the entry its `slug`, a `line`, a `warn` if children should not open it, and `"open": true`.
- When a story ends it should set `localStorage['story-seen:<slug>']`.

## Credit
The narrator is Kokoro 82M (Apache 2.0), run offline. Everything else in `the-only-shade` is generated in the page. three.js r128 (MIT).
