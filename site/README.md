# TinyKk project website

Terminal-style Vietnamese static documentation by Long Ngo. Open root index.html locally, or configure GitHub Pages: Settings > Pages > Deploy from a branch > main > /(root). No build, API keys, backend, external fonts or trackers. The interactive terminal is a documentation simulator only; commands are not executed. The metrics are snapshots from linked CI runs, not live monitoring. Update evidence and labels when changing them. MIT applies to original TinyKk source and site; third-party dependencies and data retain their own licenses.

Run node --check site/app.js and node --test site/site.test.mjs to check the static page. This is structural testing, not a browser rendering or accessibility audit.

## Applications and lattice demo
Browser demo runs the unchanged KiFa search implementation from pinned commit e9dddd339695af16d6d3651c089cf172ceb0f02c (MIT, see KIFA-LICENSE.txt). The toy corpus is project-authored, visible in UI; scoring is smoothed bigram/unigram, no neural weights. Plain mode has finite toy lexicon; CVSS mode has four documented sample codes. Unknown literals are preserved; never execute user input. Applications are research targets, not certified product integrations. Local neural commands use existing SDK. Run `node --test site/site.test.mjs site/demo.test.mjs`.
