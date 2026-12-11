# Upload Python Panthers to GitHub

Open the extracted folder that contains README.md, data, tests, dugout and run.py. In VS Code use **Terminal > New Terminal**. Run `git --version` and `git status`. If you have an existing Week 2 repository, use route A. For an entirely new project, use route B.

## A. Keep an existing Week 2 repository

1. Open your own repository on GitHub. Click **Code**, select **HTTPS** and copy the URL. Use the actual address in place of the example.
2. Run the commands below from a parent directory. The new local folder must not already exist.

```sh
git clone https://github.com/YOUR-USERNAME/python-panthers.git panthers-update
cd panthers-update
git remote -v
git status
```

3. Copy the extracted project **contents** into panthers-update, including .github and .gitignore. Keep its .git directory. Compare overlapping files and keep any unrelated coursework. Avoid copying .venv, cache folders and saved team records.
4. Run the tests using the README. Check all changes before committing.

```sh
git status --short
git diff --stat
git add .
git diff --cached --stat
git commit -m "Add Panthers scoring, season report and team points API"
git push
```

## B. Start a new repository

At [github.com/new](https://github.com/new), create python-panthers with the required visibility. Leave README, license and .gitignore unselected so the remote is empty. In the extracted project folder, run the commands below. Replace YOUR-USERNAME or paste the exact HTTPS address copied from GitHub.

```sh
git init -b main
git status --short
git add .
git diff --cached --stat
git commit -m "Build Python Panthers fantasy cricket project"
git remote add origin https://github.com/YOUR-USERNAME/python-panthers.git
git remote -v
git push -u origin main
```

If Git needs an author, set your own name and GitHub email locally with `git config user.name "Your Name"` and `git config user.email "your-email@example.com"`. Retry the commit. For HTTPS, follow the browser sign-in prompt with an account that can write to the repository.

## Verify the upload

Refresh the repository. The root should show README.md, run.py, dugout, tests and data. Confirm that .github/workflows/checks.yml and .gitignore arrived, and that .venv and data/teams.json are absent. Review the Actions checks if enabled. Clone the repository into a fresh directory and run the README setup and tests. Share the repository URL and give the reviewer access if private.

For later changes, run `git status`, stage the files you intend to send, inspect `git diff --cached`, commit and push. If a push is rejected, check the remote and incoming commits before merging. Do not force-push over existing work.

[Git downloads](https://git-scm.com/downloads) · [GitHub instructions](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github) · [Sign-in help](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)
