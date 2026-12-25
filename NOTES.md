# Notes

## Prior art

Checked 2026-12-25: 16 GitHub API queries (2 more were rate-limited), 3 GitHub web searches (0 results), 3 web searches, npm, Packagist, and guessed names on PyPI. No standalone tool that generates defective media with expected probe facts turned up. GitHub search matches only names, descriptions and topics by default, so a miss is weak evidence.

| Project | State when checked | Overlap |
|---|---|---|
| [mattppal/mcut PR #70](https://github.com/mattppal/mcut/pull/70) | 7 stars, merged 2026-09-19, active | Closest. 24 recipes and one manifest inside a TypeScript editing SDK, run with Bun. Covers VFR, rotation, no audio, truncation and byte flips. The PR does not mention SAR, interlacing or negative start. |
| [MJ12358/test-media-generator](https://github.com/MJ12358/test-media-generator) | 0 stars, pushed 2026-12-10 | Dart. Its README describes general audio, image and video generation, no defects. |
| [mahmoud0x01/render-qc](https://github.com/mahmoud0x01/render-qc) | 0 stars, pushed 2026-12-14 | A QC checker whose demo makes five clips, four of them faulty. Different defects: missing frame, peak, delay, silence. |
| [Cantemo/testmedia](https://github.com/Cantemo/testmedia) | 0 stars, last commit 2020-03-13 | Valid files at many frame rates. Needs macOS `say`. |

Chromium also keeps a documented set of [media test files](https://chromium.googlesource.com/chromium/src/+/HEAD/media/test/data/README.md), stored rather than generated.

## Decisions

- **Facts are written by hand.** Copying ffprobe output would test ffprobe against itself. The `defect` flag exists so tests can prove `clean.mp4` fails those facts.
- **Flat list of checks, not a copy of ffprobe's JSON.** Some facts need a tolerance or "less than", and a flat list is easy to read from any language.
- **Negative start is audio pre-roll in Matroska.** Shifting both streams by -0.5 s did not work cleanly. In MP4, ffmpeg wrote an edit list and ffprobe reported 0. In Matroska, the early H.264 packets came back with no timestamps. NUT refuses negative timestamps.
- **PCM audio in that file.** With AAC, ffprobe 9.0.1 and 6.1.1 disagreed on the start time by 8 ms.
- **VFR has no B-frames.** That makes the average rate derivable: 40 frames over 58/30 s is 600/29.
- **Two truncated files.** One opens and misreports its length, the other does not open. Code usually handles only the second.
- **Rotation is a display matrix**, not the old `rotate` metadata tag.
- **Python 3.12 minimum.** That is the oldest version tested, not a known technical limit.

## Checked

- Full suite on ffmpeg 9.0.1 with Python 3.14, and on ffmpeg 6.1.1 with Python 3.12, both on Linux x64.
- Six recipes were broken on purpose, one at a time. The suite failed each time.

## Not checked

- The CI workflow has not run. It needs the repository to exist.
- macOS, Windows, and ffmpeg versions other than the two above.
- How the files behave in players or browsers.

## Later

- The recipes proposed in ISSUES.md.
- Fragmented MP4, HDR metadata, missing or late keyframes, timestamp discontinuities in MPEG-TS.

## Decisions for Vinay

- **PyPI.** The name `media-pathologies` returned 404 on PyPI on 2026-12-25, so it looked free. The README says it is not on PyPI. Change that if you publish it.
- **Private vulnerability reporting.** SECURITY.md relies on it. `publish.sh` turns it on.
- **Python 3.12 minimum.** Lowering it needs a CI run on the older version.
