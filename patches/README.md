# Downstream patches

No patches yet. First build and launch clean upstream using the lock file.

The separate Linux Chromium checkout is the integration repository. Create a
downstream branch from the pinned SHA after baseline acceptance. Keep separate
commits for identity, native appearance preferences, UI resources, and each feature.
Export numbered git-format-patch files here for review and reconstruction; record
the ordered filenames in series.json. Never edit Chromium's generated outputs.

Updates use a new branch from a newly reviewed stable pin and `git am` on the
ordered patches. Conflicts require source review and regression tests, never a
blanket replacement. Old branches/build evidence remain available for diagnosis.
Do not roll users back to an older vulnerable Chromium binary.

See docs/UPDATES.md for the full process. The scripts currently build baseline
only and deliberately refuse any custom source commit.
