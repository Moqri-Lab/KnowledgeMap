The AD mechanism map had no locus coeruleus (LC) / noradrenergic content, even though human post-mortem staging places LC tau before any abnormal cortical tau and LC lesion studies in amyloid model mice show worse amyloid and glial inflammation.

## What I changed

Added a ninth arm covering the locus coeruleus and noradrenergic degeneration:

- `ad/arms/noradrenergic.json`: two nodes (`lc_tau` LC hyperphosphorylated tau, `lc_loss` LC neuron loss) and six causal steps (`lc_e1`-`lc_e6`), following `sources/ARM_SPEC.md`
- one `ARM_LABELS` line in `ad/build_ad.py`
- eight PMIDs cached in `ad/sources/abstracts.json`
- regenerated `ad/kg.json`, `ad/index.html` and `ad/QUOTE_CHECK.md` with `python3 ad/build_ad.py --offline`

The six edges match the fix proposed in issue #10: `cv_age -> lc_tau` (Braak 2011), `lc_tau -> h_tau` (Braak 2011; Ehrenberg 2017; Jacobs 2021), `lc_tau -> lc_loss` (Theofilas 2017), `lc_loss -> h_infl` and `lc_loss -> h_ab` (Heneka 2006; Heneka 2010), and `lc_loss -> h_neur` (Wilson 2013; Heneka 2006), since the map does not allow direct arrows to cognitive decline. Kang 2020's `lc_ne` node (MAO-A -> DOPEGAL -> AEP) is deliberately omitted because the build's reachability rule drops a node that is not on a cause -> AD path; that gap is recorded in a note in the arm file.

The change is purely additive: no existing node, edge or quote is modified.

## How I checked it

- Ran `python3 ad/build_ad.py --offline`: `QUOTE_CHECK.md` reports 300 evidence items checked, 300 verified, 0 failed and excluded (was 293/293).
- Rebuilt the map and loaded `ad/index.html` next to the regenerated `ad/kg.json`: the new arm appears in the arms list and all LC nodes and edges render.
- Verified the graph counts went from 8 arms / 96 states / 182 causal steps to 9 arms / 98 states / 188 causal steps, with every existing item unchanged.
- Every quote is verbatim from the Europe PMC title or abstract of its PMID, checked word for word per the spec; the eight PMIDs are cached in `sources/abstracts.json`.

## Screenshots

Both taken from the built `ad/index.html` at the same viewport (1280x900), before vs after, no console errors on either:

| Before | After |
| --- | --- |
| ![before](https://github.com/Abubakarjutt/KnowledgeMap/raw/rewire/pr-arm/ad/screenshots/pr17-before.png) 96 states, 182 steps, no LC content | ![after](https://github.com/Abubakarjutt/KnowledgeMap/raw/rewire/pr-arm/ad/screenshots/pr17-after.png) 98 states, 188 steps, the new ninth arm |

## Checklist

- [x] The change is small and focused on one issue
- [x] I followed the fix agreed in the issue comments (or explained why not)
- [x] I checked it works and nothing else broke
- [x] I added before-and-after screenshots for anything people will see
- [x] Any new figure or fact links to its source
- [x] No personal, health or private data is included
