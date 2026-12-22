# Runpoint posters

Six 18x24 posters by [Runpoint](https://runpoint.ai). Four also move, as slow seamless loops made to sit behind you on a video call.

![Rewire, Lap, Within, Field, Marble Run and Town](preview.jpg)

| Poster | Moves |
|---|---|
| Rewire | 12 second loop |
| Lap | 24 second loop |
| Within | 36 second loop |
| Field | 12 second loop |
| Marble Run | Still |
| Town | Still |

## Files

- `out/`: finished posters. `.jpg` for screens, `18x24 print.png` for printing, `.mp4` for the moving ones.
- `posters.html`: every design, drawn in code.
- `render.py`: remakes `out/`. Needs Chrome, ffmpeg and [uv](https://docs.astral.sh/uv/).
- `photos/`: the paper models in Marble Run and Town. These are AI-generated images, made with Nano Banana 3.

## Play or change one

```bash
python3 -m http.server 8000
# open http://localhost:8000/posters.html?p=rewire
# or track, nest, field, marble, town

uv run --with playwright python render.py all          # remake everything
uv run --with playwright python render.py all rewire   # remake one
uv run --with playwright python render.py sheet preview.jpg
```

The Runpoint brand guide says no looping motion. That rule is for web pages; keep these loops to calls and screens.

## Fonts and logo

Newsreader and Geist Mono are used under the SIL Open Font License, included in `fonts/`. The Runpoint name and logo belong to Runpoint Partners.
