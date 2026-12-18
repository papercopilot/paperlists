# Search a paper list locally

Search one annual JSON file in the terminal or use the Streamlit app
to explore files interactively. Both tools match text inside the fields
you choose. The search runs on your machine.

[Dataset guide](../README.md) · [Venue index](../EDITIONS.md) · [Command-line code](extract.py) · [App code](app.py)

## Search ICLR 2025

Run this example from the repository root in an activated Python
environment. The command line needs only the Python standard library.
For the example we download a fixed edition directly. With a full Git
LFS checkout you can also use `-i iclr/iclr2025.json`.

```sh
hub=https://huggingface.co/datasets/papercopilot/paperlists
rev=15b56b22978daeef614dae3dc84faac06b32d1c0
curl -fsSL --retry 3 --retry-all-errors "$hub/resolve/$rev/iclr/iclr2025.json" \
  -o iclr2025.json
python tools/extract.py retrieval -i "$PWD/iclr2025.json" \
  -f title keywords -o results.json
```

Open `results.json` to see the matches. These are the expected values.

* **274** rows match the text in the full file
  (`retrieval_before_status_filter`).
* **3,773** rows pass the status filter before text matching
  (`status_filtered_count`).
* **99** rows pass both filters (`retrieval_filtered_count`).
  The `filtered_papers` array contains these records. The tool adds
  the source filename where it is missing.

The default excludes exactly `Reject` and `Withdraw`. For example,
`Desk Reject` survives that filter. To include all statuses and require
both terms, try the following search.

```sh
python tools/extract.py "retrieval, image" -i "$PWD/iclr2025.json" \
  -f title keywords -m AND --include_rejected -o images.json
```

This example returns 22 matches.

| Option | How it works |
| --- | --- |
| `-i` | One JSON array file. Absolute paths work from any directory. Relative input paths start at the parent of the directory containing `extract.py`. |
| `-o` | JSON output path, relative to your working directory |
| `-m` | Spaces and commas separate terms. Matching ignores case and finds substrings. `OR` (the default) accepts any term. `AND` requires every term, even in different fields. |
| `-f` | By default the tool checks `keywords`, `title`, `primary_area` and `topic`. A missing field contributes no match. |

## Search in a browser

Use a Python version supported by Streamlit. From the same directory,
start the local app.

```sh
python -m pip install -r tools/requirements.txt
python -m streamlit run tools/app.py
```

1. Open the local URL printed by Streamlit. Choose **Single File** and
   upload `iclr2025.json` to select the exact edition.
2. Enter `retrieval`, choose `title` and `keywords`, and leave
   **Include rejected/withdrawn papers** unchecked.
3. Click **Search Papers**, check the 99 matches and choose
   **Download Results (JSON)** to save them.

**Conference Directory** and **Multiple Conferences** look for local
venue directories such as `iclr/`. For each selected conference the app
loads the last matching filename in alphabetical order. Check the
filename displayed before comparing results across years.

![The Streamlit search form and matching paper titles](img/image.png)

The search tools were contributed by [@hhh2210](https://github.com/hhh2210).
[Report an issue](https://github.com/papercopilot/paperlists/issues) with
the file, search mode, fields and terms.
