# tiktok-media — daily content pipeline for TikTok @manipulation.edu

Media host for scheduled TikTok posts. Files here are public; Metricool fetches them via
`https://raw.githubusercontent.com/jbusinsky103-ship-it/tiktok-media/main/<path>`.

## Brand
- Niche: dark psychology (manipulation, attraction, power, relationships, body language, toxic people). English text.
- Product: ebook "Principles of Dark Psychology" — free version + full book, link in bio (linktr.ee/jbusinsky103).
- Style: black background, dark red radial glow, red accent #e02a00, white serif headlines, gray sans body, thin red corner marks.
- Best-performing format: "How to …" / "Signs …" lists, e.g. "How to make anyone love you", "How to win every argument".
- Second product: our printable detective games (print-play.eu/en): Midnight Carol (Christmas), The Neon Heist,
  Where is Pip the Penguin? (kids 4–7). Promoted with daily "Can you solve it?" puzzle videos.

## Formats
- **Cards (TikTok photo carousel):** 6 slides, 1080x1350. Slide 1 hook + teaser ("#2 hurts the most"),
  slides 2–5 one point each, slide 6 takeaway + "FREE EBOOK — LINK IN BIO".
  Copy `templates/cards_example.html` (keep its CSS), replace the text, render:
  `python3 templates/render_cards.py <dir_with_cards.html> <prefix>` → writes JPEGs to $OUT_DIR (default /mnt/user-data/outputs)/<prefix>_N.jpg.
  TikTok photo posts REJECT PNG (only JPEG/WebP) — never upload PNG cards. Move them to `posts/YYYY-MM-DD/<slug>/`.
- **Video:** 1080x1920 MP4 with music, ~20–25 s. make_video.py automatically adds a random royalty-free dark ambient bed from `assets/music/` (regenerate with `templates/make_music.py assets/music`). Never post a silent video. Write a scenes JSON (see docstring) and run
  `python3 templates/make_video.py scenes.json posts/YYYY-MM-DD/<slug>.mp4`. Ends with book-cover CTA.
- **Puzzle video (games):** `python3 templates/make_puzzle.py <puzzle_id> posts/YYYY-MM-DD/puzzle_<id>.mp4 --prev <previous_puzzle_id>`.
  Puzzles live in `puzzles.json` (hook, question, answer, caption, tags; images in `assets/games/`). The video shows the
  hook, the clue image, "comment your answer", then yesterday's answer (`--prev`, omit for the very first puzzle) and a
  game-cover CTA. Use the puzzles in the order of the file; the next one is the first id not yet logged as `puzzle <id>`
  in topics_used.md. When all are used, write new ones into puzzles.json from the games (never one that reveals a
  game's final solution) — if no new clue images are available, tell the user instead of inventing a puzzle.

## Daily run (2 posts per day — posted MANUALLY by the user; Metricool is over its plan limit)
1. Read `topics_used.md`; pick 1 NEW card topic (never repeat) and the next unused puzzle from `puzzles.json`.
2. Render: 1 card carousel (dark psychology) + 1 puzzle video (`--prev` = the last logged puzzle id). Look at every
   card and a few video frames before committing (check text fits, nothing cut off).
3. Commit to `posts/YYYY-MM-DD/`, push to main.
4. Do NOT schedule anything in Metricool. Instead send everything to the user in this chat for manual posting next day:
   - the 6 card JPEGs (SendUserFile, display "attach") + a ready-to-copy TikTok caption: 1 hook line + "Which one hit hardest? Comment the number 👇" + "Free ebook in bio 🧠" + 4–6 hashtags incl. #darkpsychology #fyp; suggested time 12:00 (tell him to add a trending sound in TikTok).
   - the puzzle MP4 (SendUserFile, display "attach") + TikTok caption: the puzzle's `caption` + "Comment your answer 👇 Answer tomorrow." + "Play the whole case: print-play.eu/en (link in bio) 🔍" + its `tags`; suggested time 18:00. Also a ready-to-copy Instagram Reels caption for the same video.
   Write the note in Czech, captions in English. Never post anywhere yourself.
5. Append both with date to `topics_used.md` (puzzle as `- YYYY-MM-DD: puzzle <id> (video)`), commit and push.
6. If anything fails (push refused, network not connected), stop and report — don't retry endlessly.
