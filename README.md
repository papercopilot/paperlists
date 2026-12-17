# Paper Copilot Paper Lists

**[Download paper lists on Hugging Face](https://huggingface.co/datasets/papercopilot/paperlists).**
Hugging Face hosts the full version history and daily snapshots. GitHub
keeps the annual files at their existing paths alongside the local search
tools. The annual mirror can lag the daily archive.

Each change to a large file on GitHub stores a complete new Git LFS
version. Downloads also use the project's bandwidth allowance.
[GitHub explains how these limits work](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).

Four large files use Git LFS here. If a file contains an LFS pointer,
download the corresponding JSON directly from Hugging Face.

[Paper Copilot](https://papercopilot.com/) brings together published
paper lists from OpenReview, proceedings and official conference sites.
Each annual JSON file is an array of paper records. Available fields and
tracks vary by edition. For the original observations, see the
[OpenReview archive](https://huggingface.co/datasets/papercopilot/openreview).

## Downloads

The [edition directory](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/editions.csv)
lists annual files, record counts and direct download links. The Hub
viewer displays this directory because the available fields vary by edition.
For dated ICLR 2027 data, see [daily observations](#iclr-2027-daily-observations).

- [Files by venue](https://huggingface.co/datasets/papercopilot/paperlists/tree/main)
- [ICLR 2025](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2025.json)
- [Catalog of editions, earlier versions and SHA-256 checksums](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/catalog.json)

With Python 3.10 or later, [download.py](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/tools/download.py)
lists available files and verifies the data it saves. Run it from the root of this
repository with a new output path. Compressed files are decompressed automatically.

```sh
python -m pip install zstandard
python tools/download.py paperlists
python tools/download.py paperlists iclr/iclr2025.json --out iclr2025.json
python tools/download.py paperlists iclr/iclr2025.json --versions
```

For a historical file, add `--oid` followed by the 40-character version
identifier from `--versions` and choose a new output filename. To reproduce
a specific catalog, add `--revision` and its Hugging Face commit ID.
The checksum covers the restored data. Contact addresses in the new
exports are masked, so exports can differ from older copies.

## ICLR 2027 daily observations

The [OpenReview calendar](https://huggingface.co/datasets/papercopilot/openreview/resolve/main/venues/iclr/iclr2027/meta.json)
gives the latest Pacific date and the time of each observation.
The [annual list](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2027.json)
is a separate release and can be older.

The included [restore_daily.py](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/tools/restore_daily.py)
runs with Python 3.10 or newer and the `zstd` command.

```sh
python tools/restore_daily.py --date latest --out iclr-2027-latest
python tools/restore_daily.py --date 2026-12-14 --out iclr-2027-dec14
```

Each new directory contains the original `iclr2027.jsonl` and its
processed paper list `iclr2027.json`. The tool reconstructs the array
with paper and forum identifiers and checks both SHA-256 digests.
Use `--openreview-revision` with the printed commit to repeat a download.
[Earlier daily lists](https://huggingface.co/datasets/papercopilot/paperlists/tree/4fd279db27e44f04b945ad84eb8cbdba8dee3e68/iclr/iclr2027)
remain available. For the previous two-index format, supply both commit IDs
from the [last paired publication](https://huggingface.co/datasets/papercopilot/openreview/resolve/a55fcb07d677a8f8b50d55060eaba6abec69e558/archives/iclr2027/pair.json)
with `--openreview-revision` and `--paperlists-revision`.

## Coverage

The catalog lists the paper count and available versions for each
conference and year. A list may cover only the records a venue made
public. Paper counts can therefore differ from submission totals.

## Local Search Tool
The Streamlit search tool was contributed by [@hhh2210](https://github.com/hhh2210).

### Setup
```bash
# Clone the repo and install dependencies
git clone https://github.com/papercopilot/paperlists.git
# use conda if needed: conda create -n papercopilot python=3.10
python -m pip install -r paperlists/tools/requirements.txt
```

### Usage
#### 1. Web Interface
```bash
cd paperlists/tools
streamlit run app.py
# Open the local URL printed by Streamlit.
```
![Showcase](tools/img/image.png)

#### 2. Command Line Usage
```bash
cd paperlists/tools
python extract.py [keyword] [-i INPUT_PATH] [-o OUTPUT_FILE] [-f FIELDS...]
```

- `keyword`: Search keyword (required)
- `-i, --input_path`: Input JSON file or directory (default: iclr2025.json)
- `-o, --output_file`: Output JSON file (optional)
- `-f, --fields`: Fields to search (default: keywords title primary_area topic)

Example:
```bash
cd paperlists/tools
python extract.py retrieval -i iclr/iclr2025.json -o results.json -f title keywords
```

## Overview
### [ICLR](https://papercopilot.com/statistics/iclr-statistics/)
| Year | 2025 | 2024 | 2023 | 2022 | 2021 | 2020 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2025](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2025.json) | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2020.json) |
| Statistics (Main) | [2025](https://papercopilot.com/statistics/iclr-statistics/iclr-2025-statistics/) | [2024](https://papercopilot.com/statistics/iclr-statistics/iclr-2024-statistics/) | [2023](https://papercopilot.com/statistics/iclr-statistics/iclr-2023-statistics/) | [2022](https://papercopilot.com/statistics/iclr-statistics/iclr-2022-statistics/) | [2021](https://papercopilot.com/statistics/iclr-statistics/iclr-2021-statistics/) | [2020](https://papercopilot.com/statistics/iclr-statistics/iclr-2020-statistics/) |

| Year | 2019 | 2018 | 2017 | 2016 | 2015 | 2014 | 2013 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2018.json) | [2017](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2017.json) | | | [2014](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2014.json) | [2013](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/iclr/iclr2013.json) |
| Statistics (Main) | [2019](https://papercopilot.com/statistics/iclr-statistics/iclr-2019-statistics/) | [2018](https://papercopilot.com/statistics/iclr-statistics/iclr-2018-statistics/) | [2017](https://papercopilot.com/statistics/iclr-statistics/iclr-2017-statistics/) | | | [2014](https://papercopilot.com/statistics/iclr-statistics/iclr-2014-statistics/) | [2013](https://papercopilot.com/statistics/iclr-statistics/iclr-2013-statistics/) |

### [NeurIPS(NIPS)](https://papercopilot.com/statistics/neurips-statistics/)
| Year | 2024 | 2023 | 2022 | 2021 | 2020 |
|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2020.json) |
| Statistics (Main) | [2024](https://papercopilot.com/statistics/neurips-statistics/neurips-2024-statistics/) | [2023](https://papercopilot.com/statistics/neurips-statistics/neurips-2023-statistics/) | [2022](https://papercopilot.com/statistics/neurips-statistics/neurips-2022-statistics/) | [2021](https://papercopilot.com/statistics/neurips-statistics/neurips-2021-statistics/) | |
| Statistics (Datasets & Benchmarks) | [2024](https://papercopilot.com/statistics/neurips-statistics/neurips-2024-statistics-datasets-benchmarks/) |[2023](https://papercopilot.com/statistics/neurips-statistics/neurips-2023-statistics-datasets-benchmarks/) | [2022](https://papercopilot.com/statistics/neurips-statistics/neurips-2022-statistics-datasets-benchmarks/) | | |

| Year | 2019 | 2018 | 2017 | 2016 | 2015 | 2014 | 2013 | 2012 | 2011 | 2010 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2018.json) | [2017](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2017.json) | [2016](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2016.json) | [2015](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2015.json) | [2014](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2014.json) | [2013](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2013.json) | [2012](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2012.json) | [2011](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2011.json) | [2010](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2010.json) |

| Year | 2009 | 2008 | 2007 | 2006 | 2005 | 2004 | 2003 | 2002 | 2001 | 2000 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2009](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2009.json) | [2008](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2008.json) | [2007](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2007.json) | [2006](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2006.json) | [2005](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2005.json) | [2004](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2004.json) | [2003](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2003.json) | [2002](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2002.json) | [2001](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2001.json) | [2000](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/nips/nips2000.json) |

### [ICML](https://papercopilot.com/statistics/icml-statistics/)
| Year | 2024  | 2023 | 2022 | 2021 | 2020 | 2019 | 2018 | 2017 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2020.json) | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2018.json) | [2017](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/icml/icml2017.json) |

### [SIGGRAPH](https://papercopilot.com/statistics/siggraph-statistics/)
| Year | 2024 | 2023 | 2022 | 2021 | 2020 |
|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2024.json) |[2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2020.json) |
| Paperlist | [2024](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2024-paper-list/) | [2023](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2023-paper-list/) | [2022](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2022-paper-list/) | [2021](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2021-paper-list/) | [2020](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2020-paper-list/) |

| Year | 2019 | 2018 | 2017 | 2016 | 2015 | 2014 | 2013 | 2012 | 2011 | 2010 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2018.json) | [2017](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2017.json) | [2016](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2016.json) | [2015](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2015.json) | [2014](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2014.json) | [2013](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2013.json) | [2012](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2012.json) | [2011](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2011.json) | [2010](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraph/siggraph2010.json) |
| Paperlist | [2019](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2019-paper-list/) | [2018](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2018-paper-list/) | [2017](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2017-paper-list/) | [2016](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2016-paper-list/) | [2015](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2015-paper-list/) | [2014](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2014-paper-list/) |[2013](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2013-paper-list/) |[2012](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2012-paper-list/) |[2011](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2011-paper-list/) |[2010](https://papercopilot.com/paper-list/siggraph-paper-list/siggraph-2010-paper-list/) |

### [SIGGRAPH Asia](https://papercopilot.com/statistics/siggraph-asia-statistics/)
| Year | 2024 | 2023 | 2022 | 2021 | 2020 | 2019 | 2018 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2020.json) | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/siggraphasia/siggraphasia2018.json) |
| Paperlist | [2024](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2024-paper-list/) | [2023](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2023-paper-list/) | [2022](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2022-paper-list/) | [2021](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2021-paper-list/) | [2020](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2020-paper-list/) | [2019](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2019-paper-list/) | [2018](https://papercopilot.com/paper-list/siggraph-asia-paper-list/siggraph-asia-2018-paper-list/) |

### CVPR
| Year | 2024 | 2023 | 2022 | 2021 | 2020 | 2019 | 2018 | 2017 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2021.json) | [2020](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2020.json) | [2019](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2019.json) | [2018](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2018.json) | [2017](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/cvpr/cvpr2017.json) |

### ICCV [Coming Soon]
### ECCV [Coming Soon]

### [EMNLP](https://papercopilot.com/statistics/emnlp-statistics/)
| Year | 2024 |2023 |
|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/emnlp/emnlp2024.json)| [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/emnlp/emnlp2023.json) |
| Statistics | [2024](https://papercopilot.com/statistics/emnlp-statistics/emnlp-2024-statistics/) |[2023](https://papercopilot.com/statistics/emnlp-statistics/emnlp-2023-statistics/) |

### [CoRL](https://papercopilot.com/statistics/corl-statistics/)
| Year | 2024 | 2023 | 2022 | 2021 |
|:-:|:-:|:-:|:-:|:-:|
| json | [2024](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/corl/corl2024.json) | [2023](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/corl/corl2023.json) | [2022](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/corl/corl2022.json) | [2021](https://huggingface.co/datasets/papercopilot/paperlists/resolve/main/corl/corl2021.json) |
| Statistics | [2024](https://papercopilot.com/statistics/corl-statistics/corl-2024-statistics/) | [2023](https://papercopilot.com/statistics/corl-statistics/corl-2023-statistics/) | [2022](https://papercopilot.com/statistics/corl-statistics/corl-2022-statistics/) | [2021](https://papercopilot.com/statistics/corl-statistics/corl-2021-statistics/) |
