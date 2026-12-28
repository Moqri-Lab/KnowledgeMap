# Second reader brief: the strongest supporting paper of each route

You are a sceptical second reader. Read `reader_brief.md` first: its question and its four criteria are yours too.

For each GROUP, read every candidate's abstract and make your own pick **before** looking at the first reader's pick. Then compare. Keep the first reader's pick unless another paper is clearly stronger on the criteria in their stated order; when the two are close, the first reader's pick stands. Check that the `why` sentence says only what the abstract says, and rewrite it if it does not.

Return a JSON array ONLY, one object per GROUP in the order given, with keys: group, pmid, runner_up, why, changed (true or false: true when your pick differs from the first reader's), change_note (one sentence when changed, else "").
