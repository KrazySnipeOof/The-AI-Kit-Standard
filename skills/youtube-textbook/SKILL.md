---
name: youtube-textbook
description: Turn one or more YouTube videos (or a playlist) into a LaTeX textbook PDF with real extracted figures, using the user's youtube-to-textbook pipeline. Use whenever the user gives YouTube link(s) and wants a PDF, textbook, notes, or write-up of the video(s), says "make a textbook from this video", "convert these videos to a PDF", or invokes /youtube-textbook. Several links or a playlist become one combined textbook, one chapter per video.
---

# YouTube → Textbook PDF

Wraps the local project at `$HOME\youtube-to-textbook`. The project does
everything: it downloads with yt-dlp, extracts frames with ffmpeg, picks figures and
writes the LaTeX with Claude (via the API key in its `.env`), then compiles with tectonic.
Your job is to collect the links, run one command, and hand back the PDF path.

## Steps

1. **Collect the links** from the user's message. Accept `youtube.com/watch?v=`,
   `youtu.be/`, and `youtube.com/playlist?list=` URLs, plus messy pasted text (the CLI
   pulls URLs out of it). Max 30 videos per build, playlists included. If there are more,
   ask whether to split them into several builds.
   - One link → a single textbook.
   - Several links or a playlist → **one combined PDF**, one chapter per video. If the
     user wants a separate PDF for each video, run the command once per link instead.

2. **Run the build** in the background, because a build takes minutes per video:

   ```powershell
   & "$HOME\youtube-to-textbook\make_pdf.ps1" "<url1>" "<url2>" ... --out "<folder>"
   ```

   - `--out` defaults to `~/Downloads`. Use the user's folder if they named one.
   - `--zip` also writes the Overleaf-ready `main.tex + img/` zip next to the PDF.
   - `--stub` skips Claude entirely (keep-all figures, placeholder text). Use it only for
     testing the toolchain.
   - Use `run_in_background: true` and wait for the completion notice. Don't poll.
     Progress prints as `[stage] detail` lines (downloading → transcribing →
     extracting_frames → selecting_figures → authoring → compiling → bundling → done).

3. **Report** the line `PDF: <path>` (and `ZIP:` if asked), the title, and the figure count.
   If the user can see files on another device, send them the PDF.

## Failures

- `WARNING: ANTHROPIC_API_KEY not set` → the build fell back to stub mode, so the PDF has
  placeholder text. Tell the user to put a real key in
  `$HOME\youtube-to-textbook\.env` (`ANTHROPIC_API_KEY=sk-ant-...`). Never read or
  print the key.
- `Could not copy Chrome cookie database` lines are harmless noise while Chrome is open.
  yt-dlp retries without cookies. It only matters if the download then fails a "confirm
  you're not a bot" / members-only check. In that case suggest closing Chrome, or setting
  `YTDLP_COOKIES_FILE` in `.env`.
- Missing tool errors → run the environment check:
  `cd $HOME\youtube-to-textbook; $env:Path=".tools;$env:Path"; .venv\Scripts\python -m app.doctor`.
  ffmpeg, ffprobe, and tectonic live in the project's `.tools\` folder.
- Any other `ERROR:` → the CLI prints the job dir. Read its logs and the `main.tex` /
  tectonic log there before reporting back.

## Tuning

Writing style and figure rules come from `prompts/*.txt` in the project, read fresh on
every build. Models and knobs (`AUTHORING_MODEL`, `VISION_MODEL`, `SCENE_THRESHOLD`) live in
`.env`. Edit those when the user wants different output, not this skill.
