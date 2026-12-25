# Day-one issues

`publish.sh` turns each `## ` section into a GitHub issue. The five recipe commands were tried on ffmpeg 9.0.1 and 6.1.1 and gave the facts listed.

## Add a bottom-field-first interlaced fixture

`interlaced` is top field first. DV-style footage is bottom field first, and code that hardcodes the order makes motion judder.

Add an `interlaced-bff` recipe to `media_pathologies/recipes.py`. Copy `interlaced` and change three things:

- `tinterlace=interleave_bottom`
- `setfield=bff`
- `-x264-params bff=1`

Expected defect fact: `video.0.field_order` is `bb`.

Done when: the recipe is in the table, its line is in the README `list` output, the file count is updated there, and `python3 -m unittest` passes.

## Add a fixture whose audio outlasts the video

`format.duration` is the longest track, so code that uses it as the video length runs past the last frame.

Add a `long-audio` recipe: the `clean` recipe with `source(audio_seconds=3)`.

Expected defect fact: `format.duration` is about 3.0. Also check that `video.0.duration` is about 2.0.

Done when: the recipe is in the table, its line is in the README `list` output, the file count is updated there, and `python3 -m unittest` passes.

## Add a 5.1 surround fixture

Code that assumes two channels drops or misplaces the other four.

Add a `surround-audio` recipe: the `clean` recipe with `-c:a aac -b:a 256k -ac 6`.

Expected defect facts: `audio.0.channels` is 6 and `audio.0.channel_layout` is `5.1`.

Done when: the recipe is in the table, its line is in the README `list` output, the file count is updated there, and `python3 -m unittest` passes.

## Add a fixture with two audio tracks

Screen recorders often write the microphone and system sound as separate tracks. Without `-map`, ffmpeg keeps only one.

Add a `two-audio-tracks` recipe with two `sine` inputs at different frequencies and `-map 0 -map 1 -map 2`. `source()` adds one audio input, so write the second one out in the recipe.

Expected defect fact: `audio.count` is 2.

Add a test to `TrapTest` showing that converting the file without `-map` leaves one audio track.

Done when: the recipe is in the table, its line is in the README `list` output, the file count is updated there, and `python3 -m unittest` passes.

## Add a single-frame video fixture

One frame breaks code that computes intervals between frames or seeks to the middle.

Add a `single-frame` recipe: the `clean` recipe with `-frames:v 1`.

Expected defect facts: `video.0.nb_read_packets` is 1 and `format.duration` is about 0.0333. Do not check the audio duration, because ffmpeg 9.0.1 and 6.1.1 report it differently.

Done when: the recipe is in the table, its line is in the README `list` output, the file count is updated there, and `python3 -m unittest` passes.

## Add --json to verify

`verify` prints text for people. CI scripts would rather parse it.

Add a `--json` flag to `verify` in `media_pathologies/cli.py`. Print one JSON array with an object per file: `{"file": "vfr.mp4", "ok": false, "problems": ["..."]}`. Keep the exit codes as they are, and print nothing else to stdout.

Done when: `tests/test_cli.py` covers a passing and a failing directory, and the README mentions the flag.

## Run CI on macOS and Windows

Only Linux has been tested. The code uses `pathlib` and `shutil.which`, so it may already work elsewhere, but nobody has checked.

Add `macos-latest` and `windows-latest` to the matrix in `.github/workflows/ci.yml`, with an ffmpeg install step for each. Two tests may need care on Windows: `test_failed_build_leaves_nothing` uses the Unix `false` command, and `TrapTest` writes a concat list.

Done when: all three systems pass with `python3 -m unittest`, and the README gotcha about Linux is updated.
