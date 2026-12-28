# Takeoff Index forecast ledger

Every forecast Takeoff Index makes is written here before it is posted. The file only grows: past lines are never edited or deleted, and a check on every push enforces that.

## Files

- `forecasts.jsonl`: one forecast per line, written before the post.
- `resolutions.jsonl`: one resolution per line, written after the resolution date by a reviewer who did not make the forecast.

A forecast and its resolution are joined by `id`. A correction is a new line that names the line it corrects; the old line stays.

## A forecast line

| Field | Meaning |
|---|---|
| `id` | `F-0001`, `F-0002`, ... in order |
| `created` | UTC time the line was written (the commit time is the proof) |
| `question` | a yes-or-no outcome, stated so that a stranger can settle it |
| `probability` | our probability of YES, from 0.01 to 0.99 |
| `resolves_on` | the date on which the outcome is checked (UTC) |
| `resolution_source` | the file, page or feed that settles it, named in advance |
| `base_rate` | the historical frequency we started from, with how it was computed |
| `adjustment` | change from the base rate in percentage points (at most 15) and the reason |
| `post` | link to the post that announced it, added as a separate `post` line after publishing |

## A resolution line

| Field | Meaning |
|---|---|
| `id` | the forecast it settles |
| `resolved` | UTC time of the check |
| `outcome` | 1 for YES, 0 for NO |
| `evidence` | what the resolution source showed, with a link or file snapshot |
| `resolver` | who checked it (never the author of the forecast) |

## Score

The Brier score: the mean of (probability - outcome)^2 over settled forecasts. Lower is better; always answering 0.50 scores 0.25. `python3 tools/score.py` prints it from these two files.

Method and data: https://takeoffindex.github.io
