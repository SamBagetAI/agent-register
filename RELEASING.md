# Releasing

One release per real change. If nothing changed for users, there is no release.

1. Merge the pull request.
2. In `CHANGELOG.md`, rename `## Unreleased` to `## X.Y.Z (YYYY-MM-DD)` and add an empty `## Unreleased` above it.
3. Set the same version in `.claude-plugin/plugin.json`.
4. Commit on a branch, open a pull request, merge it.
5. Tag and publish (maintainer only):

```bash
git checkout main && git pull --ff-only
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin vX.Y.Z
gh release create vX.Y.Z --title "vX.Y.Z" --notes-file notes.md
```

`notes.md` is the release's section of the changelog, in this shape:

```markdown
## What changed
- One line per change, with the PR number.

## Try it
python examples/try_it.py

## Numbers
Only if a result changed. Same figures as the README, with a link to the run.
```

Versions: patch (0.1.1) for a fix, minor (0.2.0) for something new, major for a change that breaks how a Register is written or read.
