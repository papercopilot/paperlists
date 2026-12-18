# Paper Copilot Paper Lists

Find a paper, explore a research area or compare conference decisions.
[Paper Copilot](https://papercopilot.com/) combines public information
from conference websites, proceedings and OpenReview into **one current
JSON list per venue and year**. The collection covers 320 editions
across 46 venues, from 1987 to 2027.

[Browse all venues and years](EDITIONS.md) · [Download the list of files as CSV](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/editions.csv) · [Search locally](tools/README.md)

## Choose a paper list

Each file is a JSON array. Each row describes a paper or submission.
The available fields depend on what the conference published.

| Paper list | Rows | What you can study |
| --- | ---: | --- |
| [NeSy 2025](nesy/nesy2025.json) | 23 | A small example with 68 individual ratings |
| [ICCV 2023](iccv/iccv2023.json) | 2,161 | Proceedings with titles, authors and links to papers |
| [ICLR 2025](iclr/iclr2025.json) | 11,677 | Main-track decisions, reviewer scores and review lengths |
| [NeurIPS 2025](nips/nips2025.json) | 6,212 | A published paper list under the folder name `nips` |

A proceedings list can cover only published papers. A list with public
reviews can include rejected and withdrawn submissions. Check which
outcomes are present before calculating acceptance rates.

For **daily snapshots** of submissions and reviews, visit the
[OpenReview archive](https://github.com/papercopilot/openreview#daily-review-scores).

## Find the file

Files follow `<venue>/<venue><year>.json`. For example, the 1987
NeurIPS papers are in [nips/nips1987.json](nips/nips1987.json).
The [edition index](EDITIONS.md) gives every venue code, available year
and row count. The CSV has a `download` column with direct JSON URLs.

GitHub keeps all annual lists at their original paths.
[Hugging Face](https://huggingface.co/datasets/papercopilot/paperlists) also hosts each full JSON file. GitHub counts
large file downloads toward its [Git LFS bandwidth allowance](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).
Four lists use LFS — ICLR 2025, 2026 and 2027, and NeurIPS 2026.
If the file you receive starts with `version https://git-lfs.github.com/spec/v1`,
follow its CSV download link to get the full JSON.

[croissant.json](croissant.json) describes the collection for dataset
discovery.

## Read a record

The first paper in the NeSy 2025 list is *Act-to-Ground: A Framework
for Symbol Grounding in Planning Domains*. These fields describe its
three reviews.

```json
{
  "paper_id": "or:2cbCcr4fdD",
  "track": "main",
  "status": "Poster",
  "rating": "5;7;7",
  "confidence": "4;3;4",
  "wc_review": "514;707;327"
}
```

Read the values in the same position together. The first review gave
a rating of 5 with confidence 4 and contained 514 words. Here
`rating_avg` contains the mean and population standard deviation,
approximately 6.33 and 0.94.

| Information | Fields you may find |
| --- | --- |
| Paper and topic | `title`, `abstract`, `keywords`, `primary_area` |
| Authors and affiliations | `author`, `aff`, `aff_domain` |
| Conference and decision | `track`, `session`, `status` |
| Paper, code and citation links | `site`, `pdf`, `openreview`, `github`, `project`, `bibtex` |
| Identifiers | `paper_id`, `openreview_forum` or a proceedings identifier such as `pid` |
| Reviews and discussion | `rating`, `confidence`, `wc_review`, `reply_authors`, `reply_reviewers` |

An absent field or an empty score means the value is unavailable.
For example, none of the 2,161 ICCV 2023 rows includes `rating`.
Review scales and the format of aggregate fields vary by edition.

## Count papers and ratings

Run this example with the Python standard library. The download uses
a fixed release so the example remains reproducible.

```python
import json
from urllib.request import urlopen

base = "https://huggingface.co/datasets/papercopilot/paperlists/resolve/"
release = "15b56b22978daeef614dae3dc84faac06b32d1c0"
with urlopen(base + release + "/nesy/nesy2025.json") as response:
    papers = json.load(response)

ratings = [s for p in papers for s in p.get("rating", "").split(";") if s]
print(len(papers), len(ratings))  # 23 papers, 68 individual ratings
```

With a local copy, open `nesy/nesy2025.json` in Python and pass
the file to `json.load`.

**Check for repeated identifiers.** ICLR 2025 has 11,677 rows and
11,672 distinct `openreview_forum` values. Three forum IDs appear
more than once. Counting each forum once gives 3,703 accepted papers
under the labels Poster, Spotlight and Oral. For this edition,
`paper_id` is the forum ID prefixed by `or:`.

## Search and visualize

The [local search guide](tools/README.md) covers keyword filters and the
interactive Streamlit app contributed by [@hhh2210](https://github.com/hhh2210).
You can search titles and keywords, filter decisions and download
the matching records.

[Explore conference statistics](https://papercopilot.com/statistics/) · [Report a data issue](https://github.com/papercopilot/paperlists/issues)
