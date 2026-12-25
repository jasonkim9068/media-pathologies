# Security

Report a vulnerability privately through GitHub: the repository's **Security** tab, then **Report a vulnerability**. Please do not open a public issue for it.

Only the latest release gets fixes.

What the tool does:

- It runs the `ffmpeg` and `ffprobe` binaries you point it at, without a shell.
- It writes only inside the output directory.
- It makes no network connections of its own.

`verify` runs `ffprobe` on the media file and parses its sidecar. Treat files from strangers with the same care as with any use of ffprobe.

Crashes in ffmpeg itself belong to the [FFmpeg project](https://ffmpeg.org/security.html).
