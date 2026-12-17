---
title: 'Releases: CHANGELOG.md and GitHub Release on tag'
status: todo
labels:
  - epic:public-repo
priority: low
created: 2026-12-17
moved_from: TASK-H2HZZV
---

## Description

Sump is public and linked from Ed's CV, but GitHub shows no Releases and the repository has no changelog. Tag `v0.1.0` exists, and `.github/workflows/release.yml` already builds, verifies and publishes each version tag to PyPI. Commit messages are mostly Chitty bookkeeping (`chitty: edit TASK-...`), so release notes come from a hand-kept `CHANGELOG.md` (decided in the question below).

Add:

- `CHANGELOG.md` at the repository root in Keep a Changelog style: an `## [Unreleased]` section, then one `## [X.Y.Z] - YYYY-MM-DD` section per version, newest first, and no link-reference definitions at the end. Fill the `0.1.0` section, dated with the `v0.1.0` tag date, from what shipped in `v0.1.0` (`git log v0.1.0`, skipping `chitty:` commits). Entries for work since then go under `Unreleased`.
- `scripts/changelog_section.py VERSION`, a standard-library-only script that prints one version's section body from `CHANGELOG.md` in the current directory (the text between its heading and the next `## ` heading or end of file, with surrounding blank lines trimmed). It exits non-zero with a clear message when the version has no section or the section is empty. Keep the parsing in a pure function that tests call directly.
- `mate release VERSION` (`scripts/release.sh`) refuses, right after its clean-tree check, when `CHANGELOG.md` has no non-empty section for `VERSION`. The person moves the `Unreleased` entries under the new heading and commits that before releasing. `release.sh` runs the script with `python3` from its own directory, because `ReleaseCommandTests` run it in a temporary repository with no `scripts/` and a fake `uv`.
- A job in `.github/workflows/release.yml` that runs after `publish` succeeds and creates the GitHub Release for the tag with `gh release create`, using the script's output as the notes and the tag as the title, and marks `a`/`b`/`rc` tags as prereleases. Give `contents: write` to that job only; keep the existing jobs' permissions unchanged.
- In the README `Releasing` section, say the changelog section must exist before `mate release`, and that the workflow creates the GitHub Release.

Out of scope: creating the GitHub Release for the existing `v0.1.0` tag (TASK-45, a human step after this lands), attaching distributions to the Release, and generating notes from commits or tickets.

## Acceptance Criteria

- [ ] A Hypothesis property test of the section parser in a new `tests/test_changelog.py` shows that, for generated changelogs with several distinct versions and arbitrary body lines that do not start with `## `, the parser returns each version's body with surrounding blank lines trimmed, and fails loudly for a version with no section or an empty one.
- [ ] A test in `tests/test_release.py` `ReleaseCommandTests` shows `release.sh` exits non-zero, with the repository, tags and remote unchanged and neither `compatibility` nor `smoke` run, when `CHANGELOG.md` lacks the version's section. The existing tests keep passing once their fixture repository has a matching section.
- [ ] `actionlint .github/workflows/release.yml` passes, and the new job needs `publish`, is the only job with `contents: write`, and passes the script's output to `gh release create`, with `--prerelease` for `a`/`b`/`rc` tags; `python3 scripts/changelog_section.py 0.1.0` prints the `0.1.0` notes.

## Questions

- [x] Where should release notes come from? A) a hand-kept `CHANGELOG.md`, with the release step copying the new version's section into the GitHub Release (recommended: simple and readable, one more step at release time); B) generate them from the summaries of Chitty tickets done since the last tag; C) GitHub's generated notes from commits (noisy here).

  A: a hand-kept `CHANGELOG.md`; the release step copies the new version section into the GitHub Release.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:23Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:26Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:26Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:50Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:46:50Z friendly-dusky-dormouse: changed questions
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-H2HZZV
- 2026-12-17T18:52:07Z friendly-dusky-dormouse: changed questions
- 2026-12-17T19:29:01Z plan-loop: changed owner
- 2026-12-17T19:29:01Z plan-loop to-plan → planning
- 2026-12-17T19:30:25Z plan-loop: changed title, description, acceptance criteria
- 2026-12-17T19:30:30Z plan-loop planning → cold-read
- 2026-12-17T19:31:28Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:31:32Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:32:23Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:32:23Z plan-loop cold-read → to-approve
- 2026-12-17T19:33:12Z plan-loop: changed owner
- 2026-12-17T20:39:56Z human to-approve → todo
