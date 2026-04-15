# GitHub Governance Tool

This tool consolidates several scripts used for auditing GitHub repositories. it fetches metadata for a list of repositories and outputs a detailed CSV report.

## Features
- **Parallel Processing:** Uses `ThreadPoolExecutor` with 20 workers for high-speed data retrieval.
- **Codeowners Extraction:** Searches for `CODEOWNERS` in standard locations (`.github/`, root, `docs/`) and parses them.
- **Activity Tracking:** Captures the last committer's GitHub handle along with their Git name and email.
- **Contributor Insights:** Lists the top 10 contributors for each repository.
- **Robustness:** Handles API errors and access denials gracefully while saving progress incrementally.

## Prerequisites
- **Python 3.x**
- **GitHub CLI (`gh`)**: Must be installed and authenticated (`gh auth login`).

## Usage
1. Place your list of repositories (formatted as `org/repo`, one per line) in a file named `repo-list.txt` inside this directory.
2. Run the script:
   ```bash
   python gh_governance.py
   ```
3. The results will be saved to `repo_details_consolidated.csv`.
