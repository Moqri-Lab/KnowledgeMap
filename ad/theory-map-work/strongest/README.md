# The strongest supporting paper of each route

Made on 25 December 2026. For each row of the table and each route, two readers picked the one paper on the map whose abstract gives the strongest support for the route's claim. The page marks it (◆) where it is not also the most cited paper of the route (★).

1. `python3 ../gate/build_strongest.py prep` (after `../apoe4_gate/build_map.py`) writes `groups.json` (21 groups: every row and route with at least one supporting paper) and `input_0.md`, `input_1.md` (the 16 groups with two or more candidates, 163 papers, titles and abstracts).
2. A first reader follows `reader_brief.md` (`pick1_N.json`); a sceptical second reader follows `second_reader_brief.md` (`pick2_N.json`) and its pick stands. The second readers changed none of the 16 picks and reworded seven reasons to say only what the abstract says.
3. `python3 ../gate/build_strongest.py apply` writes `../apoe4_gate/map/layers/strongest.json`; `../apoe4_gate/build_map.py` puts it on the page. A group with one candidate takes that paper without a reader.

Limits: abstracts only; one pick per route; several picks were close calls (noted in the readers' `why` and in this session's record), and a pick is dropped if its paper leaves the map. Rerun the three steps after any change to the papers on the map.

On 25 December 2026 PSEN1 and APP were extended past 2020, which added supporting papers to four groups (PSEN1 production, APP production, APP-Aβ aggregation and production). Those four were read again from `input_4.md`; the picks are `pick1_4.json` and `pick2_4.json`, which replace the earlier picks for those groups. No pick changed.
