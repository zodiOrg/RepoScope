import csv
import subprocess
import os
import sys
import json
import base64
from concurrent.futures import ThreadPoolExecutor

# Configuration - Relative paths for portability
INPUT_FILE = 'repo-list.txt'
OUTPUT_FILE = 'repo_details_consolidated.csv'
MAX_WORKERS = 20

def run_gh_api(endpoint):
    """Executes a GH API command and returns the JSON response."""
    cmd = ["gh", "api", endpoint]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return json.loads(result.stdout)
    except Exception:
        pass
    return None

def get_codeowners(repo):
    """Finds and parses CODEOWNERS file, cleaning formatting for CSV."""
    locations = ['.github/CODEOWNERS', 'CODEOWNERS', 'docs/CODEOWNERS']
    for loc in locations:
        data = run_gh_api(f"repos/{repo}/contents/{loc}")
        if data and isinstance(data, dict) and 'content' in data:
            try:
                # Decode base64 content
                content_b64 = data['content'].replace('\n', '')
                decoded = base64.b64decode(content_b64).decode('utf-8', errors='ignore')
                
                # Extract owners, ignoring comments and patterns
                owners = set()
                for line in decoded.splitlines():
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split()
                        if len(parts) > 1:
                            for part in parts[1:]:
                                if part.startswith('@') or '@' in part:
                                    owners.add(part)
                return '; '.join(sorted(owners)) if owners else "No Owners Defined"
            except Exception:
                return "Error Parsing"
    return "Not Found"

def get_last_commit_details(repo):
    """Fetches GitHub login and Git Author Name/Email of the last commit."""
    data = run_gh_api(f"repos/{repo}/commits/HEAD")
    if data and isinstance(data, dict):
        # GitHub Handle
        handle = data.get('author', {}).get('login') if data.get('author') else "No GH Account"
        
        # Git Metadata
        commit = data.get('commit', {})
        git_author = commit.get('author', {})
        name = git_author.get('name', 'Unknown')
        email = git_author.get('email', 'Unknown')
        
        return f"{handle} [{name} <{email}>]"
    return "Unknown"

def get_contributors(repo):
    """Retrieves top 10 contributors logins."""
    data = run_gh_api(f"repos/{repo}/contributors?per_page=10")
    if isinstance(data, list):
        logins = [u['login'] for u in data if isinstance(u, dict) and 'login' in u]
        return ", ".join(logins)
    return "None"

def process_repo(repo):
    """Full processing pipeline for a single repository."""
    repo = repo.strip()
    if not repo: return None
    
    try:
        print(f"[*] Processing {repo}...")
        
        # Verify repo access first
        check = run_gh_api(f"repos/{repo}")
        if not check or 'id' not in check:
            return [repo, "Access Denied/Not Found", "N/A", "N/A"]

        codeowner = get_codeowners(repo)
        last_commit = get_last_commit_details(repo)
        contributors = get_contributors(repo)
        
        return [repo, codeowner, last_commit, contributors]
    except Exception as e:
        return [repo, f"Error: {str(e)}", "Error", "Error"]

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    with open(INPUT_FILE, 'r') as f_in:
        # Load repos and skip CSV header if present
        lines = [line.strip() for line in f_in.readlines() if line.strip()]
        if lines and ("Repository" in lines[0] or "Repo" in lines[0]):
            lines = lines[1:]

    total = len(lines)
    print(f"Starting consolidation of {total} repositories using {MAX_WORKERS} workers...")

    with open(OUTPUT_FILE, 'w', newline='') as f_out:
        writer = csv.writer(f_out)
        writer.writerow(['Repository', 'Codeowners', 'Last Commit User', 'Top Contributors'])
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # map ensures we write to the CSV in the same order as the input list
            results = executor.map(process_repo, lines)
            for result in results:
                if result:
                    writer.writerow(result)
                    f_out.flush()

    print(f"\nCompleted! Report saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
