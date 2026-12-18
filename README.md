# Paper Copilot Paper Lists

This repository contains the annual paper lists and tools to search them
on your own machine. [Paper Copilot](https://papercopilot.com/) combines
titles, authors and publication links from conference sites and proceedings
with public OpenReview records where available. Each conference year has
its own JSON array, with one paper record per entry.

[Browse all venues and years](EDITIONS.md) · [Download the CSV index](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/editions.csv) · [Search in Python or Streamlit](tools/README.md)

## Pick a paper list

| File in this repository | Rows | A good starting point for |
| --- | ---: | --- |
| [NeSy 2025](nesy/nesy2025.json) | 23 | Trying a small file with public scores |
| [ICCV 2023](iccv/iccv2023.json) | 2,161 | Searching proceedings for titles, authors and PDFs |
| [ICLR 2025](iclr/iclr2025.json) | 11,677 | Connecting decisions with review scores |
| [NeurIPS 2025](nips/nips2025.json) | 6,212 | Exploring the venue stored under `nips` |

**Coverage varies by edition.** A proceedings list may contain only
published papers. An edition with public reviews can include withdrawn
or rejected submissions too. Use the conference's submission total
when estimating acceptance rates. For dated score changes and other
tracks, see the [OpenReview archive](https://huggingface.co/datasets/papercopilot/openreview).

## How the files are organized

| Path | Contents |
| --- | --- |
| `<venue>/<venue><year>.json` | Annual paper list. For instance, [nips/nips1987.json](nips/nips1987.json) is the 1987 NeurIPS list. |
| [EDITIONS.md](EDITIONS.md) | Every available year, by conference, with row counts |
| [tools/extract.py](tools/extract.py) and [tools/app.py](tools/app.py) | Command-line search and an interactive browser |
| [tools/download.py](tools/download.py) and [tools/restore_daily.py](tools/restore_daily.py) | Retrieve a verified file version or a dated ICLR observation |
| [croissant.json](croissant.json) | Machine-readable metadata describing the collection |

GitHub keeps the annual files at their familiar paths. [Hugging Face](https://huggingface.co/datasets/papercopilot/paperlists)
hosts the complete version history and verified downloads. Each new
version of a Git LFS file uses its full size in storage and downloads
count toward the [GitHub bandwidth allowance](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).

**Four files use Git LFS** — ICLR 2025, 2026 and 2027, and NeurIPS 2026.
If a download starts with `version https://git-lfs.github.com/spec/v1`,
you have the pointer. Follow the download for that year in
[editions.csv](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/editions.csv) or use the example below.

## Read a file from GitHub

If you have this repository, run the Python example from its root.
For a small checkout with just the search tools and the NeSy lists,
start here.

```sh
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/papercopilot/paperlists.git
cd paperlists
git sparse-checkout set tools nesy
```

The following example uses only the Python standard library.

```python
import json

with open("nesy/nesy2025.json", encoding="utf-8") as source:
    papers = json.load(source)
ratings = [s for p in papers for s in p["rating"].split(";") if s]
print(len(papers), len(ratings))
```

**Expected output** `23 68`. Each row describes one paper. The 68
individual ratings are spread across the 23 rows.

## Compare a reviewed edition with proceedings

The two downloads below use a fixed release from Hugging Face so the
results are reproducible even if the annual files change on GitHub.
Run them in your checkout, or in a new directory if you need only the
paper lists.

```sh
base=https://huggingface.co/datasets/papercopilot/paperlists/resolve
rev=15b56b22978daeef614dae3dc84faac06b32d1c0
curl -fsSL --retry 3 --retry-all-errors "$base/$rev/iclr/iclr2025.json" \
  -o papers.json
curl -fsSL --retry 3 --retry-all-errors "$base/$rev/iccv/iccv2023.json" \
  -o iccv.json
```

```python
import json

with open("papers.json", encoding="utf-8") as source:
    papers = json.load(source)

forums = {p["openreview_forum"] for p in papers}
accepted = {
    p["openreview_forum"] for p in papers
    if p.get("status") in {"Poster", "Spotlight", "Oral"}
}
print(len(papers), len(forums), len(accepted))

with open("iccv.json", encoding="utf-8") as source:
    proceedings = json.load(source)
print(len(proceedings), sum("rating" in p for p in proceedings))
```

| Edition | Expected output | Interpretation |
| --- | --- | --- |
| ICLR 2025 | `11677 11672 3703` | Three forum IDs recur, adding five rows. There are 11,672 distinct submissions, of which 3,703 have one of the three acceptance labels used here. |
| ICCV 2023 | `2161 0` | All 2,161 rows lack the `rating` field. Their review scores are unknown. |

To join the ICLR list to [the source observations](https://huggingface.co/datasets/papercopilot/openreview),
first select `track == "main"` in the source. Its `id` values match the
11,672 distinct `openreview_forum` values here. Check for repeated IDs
before aggregating. Keep the original rows if you need to investigate them.

## Read a record

| Question | Fields to check |
| --- | --- |
| What was the paper about? | `title`, `abstract`, `keywords`, `primary_area` |
| Who wrote it and where can I read it? | `author`, `aff`, `site`, `pdf`, `openreview` |
| Which track and outcome? | `track`, `status`, sometimes `session`. Labels depend on the edition. |
| How do I identify it? | The ICLR example has `paper_id` = `or:00SnKBGTsz` and `openreview_forum` = `00SnKBGTsz`. Some proceedings supply only local IDs such as `pid`. |
| What did reviewers report? | In that record `rating` is `"6;8;8;8"` and `rating_avg` is approximately `[7.5, 0.866]` (mean and standard deviation). `confidence` stores a separate score per review. |

Check the actual fields before filtering across venues. Treat a missing
field or empty score string as unavailable. A field such as `rating_avg`
can change shape between releases.

## Search a list

The [search guide](tools/README.md) covers the command line, the Streamlit
interface and status filters. To try a title and keyword search, keep
`papers.json` from the example above.

```sh
python tools/extract.py retrieval -i "$PWD/papers.json" \
  -f title keywords -o found.json
```

The search finds 274 matches before filtering and saves 99 rows under
`filtered_papers`. It excludes the exact labels `Reject` and `Withdraw`
by default. Use `--include_rejected` to retain them. For an
acceptance-only analysis, select the relevant decision labels explicitly.
The local search tools were contributed by [@hhh2210](https://github.com/hhh2210).

## Recover an earlier annual list

Run the commands below from the repository root with Python 3.10+.
The catalog commit (`--revision`) identifies the index. A file version
(`--oid`) selects one entry in it. The reader checks the restored bytes
and refuses to overwrite an existing output file.

```sh
python -m pip install zstandard
PL_REV=290897497ef6cad3066cc6dbc0761b350909eb98
python tools/download.py paperlists iclr/iclr2025.json \
  --revision "$PL_REV" --versions
python tools/download.py paperlists iclr/iclr2025.json \
  --revision "$PL_REV" --oid 0617be12b6b2b7a1f4f08aff996f2e5e6cc52ad9 \
  --out earlier.json
```

This earlier version also contains 11,677 rows. The decisions differ
from the annual example. Save the version ID and the printed SHA-256
checksum with your results. Public downloads mask contact addresses,
so a historical Git copy may have different bytes.

## ICLR 2027 by date

For the state of a submission on a particular day, use the
[observation calendar](https://huggingface.co/datasets/papercopilot/openreview/blob/main/venues/iclr/iclr2027/meta.json).
The annual file can be older. The calendar uses Pacific dates, with one
selected capture per day. `latest` gives the newest date and `completed_at`
gives the collection time for each entry in `snapshots`.

Run the included daily reader from the repository root with Python 3.10+
and the `zstd` command on your path.
The Python package `zstandard` alone does not install that command.

```sh
python tools/restore_daily.py --date 2026-12-14 --out iclr-2027-dec14
```

The new directory contains `iclr2027.jsonl` (observations) and
`iclr2027.json` (the paper list reconstructed from those observations).
The reader verifies both checksums. The December 14 capture has 42,762
records. For a new date, use `--date latest` and a fresh output directory.
Save the printed commit and pass it back with `--openreview-revision` to
repeat the same selection.

For older runs that used [two separate indexes](https://huggingface.co/datasets/papercopilot/openreview/resolve/a55fcb07d677a8f8b50d55060eaba6abec69e558/archives/iclr2027/pair.json),
pass the two recorded commits as `--openreview-revision` and
`--paperlists-revision`. The [earlier daily lists](https://huggingface.co/datasets/papercopilot/paperlists/tree/4fd279db27e44f04b945ad84eb8cbdba8dee3e68/iclr/iclr2027)
remain accessible at that version.

[Explore conference statistics](https://papercopilot.com/statistics/) · [Report a problem with an edition](https://github.com/papercopilot/paperlists/issues)
