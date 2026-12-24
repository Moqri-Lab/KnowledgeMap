# Route verdict second reader

Input: the same papers as the route verdict reader (pmid, title, system, abstract, `route`, `claim`), each with the first reader's answer under `first_reader` (`verdict`, `apoe_effect`, `result`).

Read `screening/12_route_verdict_reader.md` for the questions and the allowed values. Read every abstract in full and judge each paper yourself, from the title and abstract only. Be sceptical: check the first reader's verdict against the words of the abstract. Change it only when the abstract supports a different value better.

Check in particular:

- the direction: reread which variant had more and which less, and whether that matches or opposes the claim as worded;
- `Supports` or `Contradicts` given where the abstract compares variants on a different outcome from the route's step;
- `Not compared` given where the abstract does report an apoE4 against apoE3 or apoE2 difference on the step;
- `Mixed` given where one direction is clearly the main result.

Output: a JSON list in input order, one object per paper, with keys `pmid`, `verdict`, `apoe_effect`, `result`, `agree` (true if you kept the first reader's `verdict` and `apoe_effect`, false otherwise), `reason` (required when `agree` is false: at most 20 words naming the words in the abstract that decide it; otherwise an empty string). Keep the first reader's `result` unless it is wrong. Every input paper must appear once. The second reader's list stands.
