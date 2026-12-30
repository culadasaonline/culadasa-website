# Working files for the search by subject

Kept so the work can be audited or repeated; none of it is published on the site.

- `q2/prep.py` writes the batches the readers were given (`gen-NN.txt`, `parts-list.txt`, `nom-N.txt`); `GEN_BRIEF.md` and
  `NOM_BRIEF.md` are their briefs; `out-NN.json` and `nomout-N.json` are what they returned.
- `key/excerpts.py` writes the grading batches, `key/BRIEF.md` is the graders' brief, `grades-*.json` are their grades,
  `key/merge.py` merges a round into `tools/data/search_key.json`, `key/sweep.py` scores a set of settings.
