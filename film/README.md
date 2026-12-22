# film

How the 32-second film is made. Everything runs on a laptop CPU.

| Step | Script | What it does |
|---|---|---|
| 0 | — | Download two Wikimedia Commons photos into `inputs/`: `Seikilos2.tif` (Nationalmuseet, CC BY-SA 3.0) and `Seikilos_epitaph_04.jpg` (Artem.G, CC BY-SA 4.0) |
| 1 | `upscale.py` | 4× super-resolution of the small museum detail photo (EDSR) → `up.png` |
| 2 | `build_background.py` | Removes the column from the gallery photo, leaving the wall and plinth → `bg.npy` |
| 3 | `build_texture.py` | Unrolls the column photo onto a cylinder, aligns the detail photo to it with 113 template matches + RANSAC affine (67 inliers), fills the back with marble → `tex3.npy`, `align.json` |
| 4 | `sound.py` | Plucked-string (Karplus–Strong) lyre for the 37 notes, drone, stone rumble, scan ticks, reverb → `sound.wav` |
| 5 | `render.py` | Draws each frame: rotating column, lock-on, scan, note-by-note playback with the piano roll, verdict |

```bash
python upscale.py && python build_background.py && python build_texture.py && python sound.py
python render.py out.mp4
ffmpeg -i out.mp4 -i sound.wav -c:v copy -c:a aac -shortest final.mp4
```

The column turns once (7° → 367°) in 4.2 s with ease in/out, so it ends on the face it started on. The top of the stone is mapped onto the same cylinder as the body, so the whole column turns as one piece.
