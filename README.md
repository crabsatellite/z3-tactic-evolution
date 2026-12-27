# Does a Solver Lead Survive a Change of Run?

A study of archived measurements for a Z3 portfolio. For each problem choose a complete pair of answers from one recorded run, then let that choice vary across problems. The smallest remaining lead against bare `smt` was 31 solves on MathProblems and 5 on Dartagnan. For Test and the disjoint part of AProVE, changing four and five pairs respectively can remove the lead in at least one block. These are finite sensitivity calculations.

[Paper and version history](https://doi.org/10.5281/zenodo.18909824)

## Repeat the analysis

Use Python 3.10 or later, with no additional libraries. In the repository root run the following command.

```
python repeat_audit.py
```

In a standalone archive without the data folder, run `python fetch_inputs.py` first. This downloads [the public source snapshot](https://github.com/crabsatellite/z3-tactic-evolution/tree/6b5bd82ca2fe68044d853450c9a2722f3237b2b5) and extracts the 78 inputs after checking their SHA-256 digests in `inputs.json`. Existing files with different bytes are left untouched. On Windows, avoid newline conversion. If an older checkout already converted the data, use an empty directory with the standalone archive. Compare the JSON output to `results.json`.

Each row in `budgets` lists the starting lead, the counts of possible two- and one-unit losses, and the minimum number of replacements that removes the lead. A null last field means that the lead survives every such choice. Zero means that the starting lead was already nonpositive. The paired and unpaired arrays give the two extreme totals. The points array reports the mean and conventional lower and upper interval in percentage points under the assumptions in the paper.

## Arithmetic

```
lean --trust=0 RepeatChoice.lean
```

Use the version in `lean-toolchain`. The seven theorems check the discrete optimization over integer counts. Python handles path matching and solver records. Neither step recertifies solver answers.

## Historical material

Files under src, scripts and configs belong to the earlier solver experiments. The analysis uses observations already present in the archive. It does not rerun the solver. The 400 validation paths were available during early development. We exclude 189 shared AProVE paths. Do not use older statements of complete separation, equal CPU time or uniformly positive interval lower limits.

Alex Chengyu Li. Software under the MIT licence. See the paper for the measurement protocol and scope.