# Contributing

Setup is a clone and an ffmpeg with libx264. Run the tests with:

```sh
python3 -m unittest
```

## What gets merged quickly

- **A new pathology**, as one entry in `media_pathologies/recipes.py`. It needs one ffmpeg command, a `trap` you have seen happen, and at least one fact marked `defect=True` that `clean.mp4` fails. The per-fixture tests are created from the table, and the `list` output in the README needs the new line.
- **A test for a trap** that is currently only described.
- **A fix for an ffmpeg version** where a fixture fails. Include the output of `ffmpeg -version` and `python3 -m media_pathologies verify`.
- **A correction** to a summary, trap or README sentence that is wrong.

## What gets closed

- **Binary media files.** Everything is generated.
- **Runtime dependencies**, or anything that uses the network.
- **Expected facts pasted from ffprobe** without a reason for the number. If ffprobe says `600/29`, the comment should say where 600/29 comes from.
- **Fixtures with two defects at once.** Send two fixtures.
- **Files made to crash or exploit decoders.** That is a fuzzer's job.
- **Repair or conversion features.** This tool makes broken files. It does not fix them.
