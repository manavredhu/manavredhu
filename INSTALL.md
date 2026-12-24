# Install Manav's pixel-terminal profile

This package is ready for the public profile repository **manavredhu/manavredhu**. No changes have been published.

## Quick setup in GitHub (no command line)

1. Download and extract the ZIP to a new folder. Keep a backup of your current profile README and assets.
2. Open https://github.com/manavredhu/manavredhu and select the default branch (usually main).
3. Click **Add file → Upload files**.
4. Drag in the extracted `README.md` file and the entire `assets` folder (not the ZIP or the outer folder). Make sure the upload shows `README.md` and `assets/hero.gif` at the repository root.
5. Review the changed files. Use the commit message `Redesign GitHub profile README`, then commit. The existing README will be replaced; unrelated repository files are not deleted.
6. Visit https://github.com/manavredhu and refresh. GitHub may cache images briefly.

Do not remove old assets before the new README is working. You can clean unused files later.

## Optional: automatically refresh the two PR charts

The charts are initially generated from the verified public PR search snapshot on 24 December 2026. They depict PR openings, not total commits/contributions or an actual GitHub streak. The Actions workflow is optional. It searches public pull requests and updates only `assets/stats.svg` and `assets/activity.svg`. It uses the built-in repository token; you do not need to create or expose a personal access token.

To install with Git, open the extracted folder first and copy README.md, assets, scripts, and .github/workflows/profile-activity.yml into an existing clone of your profile repository, preserving directories. In PowerShell, confirm that you are in the correct clone:

```powershell
git status
git remote -v
git add README.md assets scripts .github/workflows/profile-activity.yml
git diff --cached --stat
git commit -m "Redesign profile README"
git push origin main
```

If your default branch is not main, use that actual branch name. You can instead upload the scripts folder in GitHub and create the workflow at the exact path `.github/workflows/profile-activity.yml` from the supplied file.

After committing the workflow, open the Actions tab → Refresh public contribution charts → Run workflow. Review its results. If it cannot push due to repository/workflow permissions, keep the static charts or review the repository's authorized Actions settings. It does not require any personal token. Daily updates run at 02:17 UTC.

## Notes

- The core layout uses GitHub-compatible HTML image tags, relative paths, static SVGs, and standard animated GIF files.
- Hero, timeline, skills and footer animate; the charts are static SVGs for reliable updating and legibility.
- Asset paths begin with `./assets/`; do not move the images elsewhere without changing README links.
- The separate animated HTML and PNG previews are for local review and do not need to be uploaded.
- The package deliberately excludes invented follower counts, unverified whole-account contribution totals, and a false claim of GSoC or LFX selection.
- SQL and Pandas are labeled learning areas. Personal contact details, college name and precise location are not required for this public technical profile.
- Preview validation was local; live GitHub rendering, image-cache timing, and the optional workflow require the user's repository commit and run to verify.
