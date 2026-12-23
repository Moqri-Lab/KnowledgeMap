# Route split, first reader

Input: the relevant research papers tagged `Aggregation state` (pmid, title, system, abstract). Read every abstract in full.

For each paper choose the ONE sub-group that best describes what its own data measured:

- `Binding`: how strongly, how fast or to which form (monomer, oligomer, fibril) apoE binds Aβ; apoE-Aβ complex formation or levels; the binding site.
- `Fibril formation in the test tube`: apoE's effect on Aβ aggregation in vitro: fibril or oligomer formation, nucleation, kinetics.
- `Deposition and seeding in animals`: plaque deposition in vivo as the readout of aggregation: fibrillar vs diffuse deposits, seeding stage, plaque morphology, anti-apoE antibodies or blockers of the apoE-Aβ interaction.
- `ApoE in human plaques`: apoE found in or co-deposited with amyloid in human tissue, or apoE-Aβ complexes measured in human brain or fluid.
- `ApoE's own structure and aggregation`: apoE's folding, stability, self-aggregation, fragments or post-translational changes.
- `Other`: none of the above; say what it is.

`isoform_result`, from the paper's own result: `E4 more` | `E4 less` | `No difference` | `Mixed` | `Not compared`.

Output: JSON list in input order, keys `pmid`, `subgroup`, `isoform_result`, `note` (at most 20 words).

The sub-groups map to two routes: `Binding`, and soluble-complex papers in human tissue, go to the route `Binding`; fibril formation, deposition and seeding, apoE inside deposits, and apoE's own aggregation go to `Fibril and plaque formation`; `Other` goes to `Neither`.
