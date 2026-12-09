# Claude instructions

Also read `AGENTS.md` if it has other project instructions.

## Privacy rules (this repository is public)

Never write any of the following into code, tests, fixtures, docs, commit messages, or pull request and issue text:

- Real names of family members or any other real person, apart from the maintainer's GitHub username.
- Real device or computer names, real usage or viewing history, schedules, ages or locations.
- The maintainer's home domain or its subdomains, personal email addresses, LAN IP addresses, host names or local user paths (such as `C:\Users\<name>`).
- Secrets of any kind: API keys, tokens, passwords, cookies.

Use placeholders instead: people **Alex, Sam, Jordan, Riley**; domain **`example.com`** (for example `app.example.com`); IP addresses **`192.0.2.x`**; paths **`C:\Users\dev`**. Real values belong in local, git-ignored settings (`.env`, `~/.gradle/gradle.properties`), never in the repository.

A CI check (`privacy-check`) rejects pushes that add known private terms. If it fails, remove the detail and rewrite the commit. Don't work around the check, and don't add the terms to any file.
