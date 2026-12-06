# Notice

This folder contains the extract-taste skill from ibelick/skills
by Julien Thibeaut, https://github.com/ibelick/skills
(`skills/extract-taste/`), licensed under the MIT License (`LICENSE`
in this folder). Copyright (c) 2026 Julien Thibeaut. The pinned commit
and a SHA-256 of every vendored file are in `VENDORED.json`.

## Changes made by vstack

The upstream files are copied unmodified, apart from these:

- Renamed upstream `SKILL.md` to `GUIDE.md`, so agent hosts load the vstack
  wrapper. The text is unchanged.
- Added `SKILL.md` (the vstack wrapper), this `NOTICE.md`, and `VENDORED.json`.

To resync, copy the four upstream files from `skills/extract-taste/` at the
new commit, rename `SKILL.md` to `GUIDE.md` again, and update the pinned
commit and hashes in `VENDORED.json`.
