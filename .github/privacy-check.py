#!/usr/bin/env python3
"""Fail if new commits add text that matches a private term.

Terms come from the PRIVACY_TERMS environment variable (one case-insensitive regex per
line; blank lines and lines starting with # are ignored). In CI it is the encrypted repo
secret of the same name. Matched text is never printed: findings name only the commit,
the file and line, and the term's number in the list.

What is checked, for each new commit: added lines of the diff, file paths, the commit
message, and the author/committer names and emails.

Range: BEFORE..AFTER (env). If BEFORE is missing or unknown (new branch), the range
starts at the merge base with origin/<DEFAULT_BRANCH>.
"""
import os
import re
import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def is_commit(sha):
    return bool(sha) and set(sha) != {"0"} and git("cat-file", "-e", sha + "^{commit}").returncode == 0


def load_terms():
    raw = os.environ.get("PRIVACY_TERMS", "")
    terms = []
    for line in raw.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(re.compile(line, re.IGNORECASE))
    return terms


def commit_range():
    after = os.environ.get("AFTER") or "HEAD"
    before = os.environ.get("BEFORE", "")
    if is_commit(before):
        return git("rev-list", "--reverse", f"{before}..{after}").stdout.split()
    default = os.environ.get("DEFAULT_BRANCH") or "main"
    base = git("merge-base", f"origin/{default}", after).stdout.strip()
    if base:
        return git("rev-list", "--reverse", f"{base}..{after}").stdout.split()
    return [git("rev-parse", after).stdout.strip()]


def added_lines(commit):
    """Yield (path, new_line_number, text) for every added line in the commit."""
    out = git("show", "--format=", "--no-color", "--no-ext-diff", "-p", "--diff-merges=first-parent", commit).stdout
    path, line_no = None, 0
    for line in out.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
            if path:
                yield path, 0, path  # the path itself
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            line_no = int(m.group(1)) if m else 0
        elif path is not None:
            if line.startswith("+"):
                yield path, line_no, line[1:]
                line_no += 1
            elif not line.startswith("-"):
                line_no += 1


def main():
    terms = load_terms()
    if not terms:
        if os.environ.get("ALLOW_MISSING_TERMS") == "1":
            print("::warning::PRIVACY_TERMS is not available (fork pull request); privacy check skipped.")
            return 0
        print("::error::PRIVACY_TERMS secret is not set for this repository.")
        return 1

    commits = [c for c in commit_range() if c]
    findings = 0
    for commit in commits:
        short = commit[:8]
        meta = git("show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", commit).stdout
        for i, rx in enumerate(terms, 1):
            if rx.search(meta):
                print(f"::error::Commit {short}: author, committer or message matches private term #{i}")
                findings += 1
        for path, line_no, text in added_lines(commit):
            for i, rx in enumerate(terms, 1):
                if rx.search(text):
                    where = f"file={path},line={line_no}" if line_no else f"file={path}"
                    what = "file name" if line_no == 0 else "added line"
                    print(f"::error {where}::Commit {short}: {what} matches private term #{i}")
                    findings += 1

    print(f"Checked {len(commits)} commit(s) against {len(terms)} private term(s): {findings} finding(s).")
    if findings:
        print("Remove the private detail (see the Privacy rules in AGENTS.md) and rewrite the commit; "
              "do not work around this check.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
