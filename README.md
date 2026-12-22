# Reading the oldest complete song off its stone

*A 2,000-year-old marble column, 37 carved signs, one octave, 18 seconds of music — read sign by sign and played back.*

| Film | What it does |
|---|---|
| [![preview](media/preview.webp)](media/astra-oldest-song.mp4) | ASTRA 6.3 turns the Seikilos column once, locks onto the inscription, finds the 37 small letters written above the words, maps each to a pitch and plays the song on a lyre. [Listen to the melody alone](media/melody.mp3). |

**Contents** · [Abstract](#abstract) · [Findings](#findings) · [1. Background](#1-background) · [2. Methods](#2-methods) · [3. Results](#3-results) · [4. Checks](#4-checks) · [5. Community review](#5-community-review) · [6. Limitations](#6-limitations) · [Reproduce it](#reproduce-it) · [FAQ](#faq) · [Statements](#statements) · [References](#references)

---

## Abstract

The Seikilos epitaph is a small marble column from Tralles, near modern Aydın in Turkey, carved in the 1st century AD and now in the National Museum of Denmark. Above six of its twelve lines of Greek text sit small letters that look like decoration. They are not. They are musical notation, and together with the words they make the oldest complete piece of music to survive anywhere.

ASTRA 6.3 was given two photographs of the stone. It unrolled the column into a flat image, located all **37** notation signs, read each letter as a pitch, used the length marks above the signs for note duration, and played the result. The song spans exactly **one octave (E4–E5)**, lasts **48 eighth-notes** (18.2 s at the tempo used here), and leans on two pitches, **A** and **E**, which open and close its phrases.

## Findings

| # | Finding | Value |
|---|---|---|
| F1 | Musical signs on the stone | **37** |
| F2 | Sung lines | **4** (7, 9, 10 and 11 notes) |
| F3 | Range | **E4 – E5**, one octave, 8 pitches |
| F4 | Most used pitches | **A4 and C#5** (8 each); A4 is held longest (11 beats) |
| F5 | Length | **48 eighth-notes**, 18.2 s at ♪ = 0.38 s |
| F6 | Last note | **E4**, the lowest note in the song, an octave under the opening leap |
| F7 | Age | carved **1st century AD**, ~2,000 years |

---

## 1. Background

| Item | Value | Source |
|---|---|---|
| Object | Marble column (stele), inv. 14897 | National Museum of Denmark |
| Found | 1883, Tralles (Aydın, Turkey), by W. M. Ramsay | [1], [2] |
| Date | 1st century AD (letter forms) | [1] |
| Text | 5 lines of dedication + 4 sung lines + signature | [1] |
| Notation | Greek vocal notation: letters above syllables, with length marks | [1], [3] |
| Pitch centres | signs **C** and **Z** = A and E in the usual two-sharps transcription | [1] |

The sung text, in English:

> While you live, shine. / Don't grieve at all. / Life is short, / and time takes its toll.

## 2. Methods

```mermaid
flowchart LR
    A[gallery photo<br/>whole column] --> C[unroll onto a cylinder<br/>R = 315 px]
    B[museum detail photo<br/>4× EDSR upscale] --> D[align to C<br/>113 matches, 67 inliers]
    C --> E[column texture]
    D --> E
    E --> F[find signs above<br/>the words: 37]
    F --> G[letter → pitch<br/>C Z I K O Φ …]
    F --> H[length marks → duration<br/>1, 2 or 3 beats]
    G --> I[note table<br/>data/notes.csv]
    H --> I
    I --> J[lyre synthesis<br/>media/melody.mp3]
```

**Signs.** The notation sits in the gaps between the sung lines. Each sign was boxed on the museum photo and numbered in reading order (Figure 1); its coordinates are in `data/notes.csv`.

**Pitch.** Each letter stands for one pitch (`data/signs.csv`). Using the standard transcription a fourth above the original key [1]: Z = E5, I = D5, K = C#5, O = B4, C = A4, Φ = G4, with two lower signs for F#4 and E4 at the very end.

**Length.** A plain sign lasts one beat; a length mark above it makes it two or three beats. The beat used in the film is one eighth-note = 0.38 s.

**Sound.** Each note is a plucked string (Karplus–Strong), close to a small lyre.

## 3. Results

![signs on the stone](figures/01-signs-on-stone.png)

**Figure 1.** The 37 signs on the stone, numbered in playing order and coloured by sung line.

![melody](figures/02-melody.png)

**Figure 2.** The song as a piano roll. Lines 2–4 rise early and settle back down; the last line falls the whole octave to E4.

| Line | Words | Notes |
|---|---|---|
| 1 | hóson zêis phaínou — *While you live, shine* | A4 E5 E5 C#5 D5 E5 D5 |
| 2 | mēdèn hólōs sù lupoû — *Don't grieve at all* | C#5 D5 E5 D5 C#5 B4 A4 B4 G4 |
| 3 | pròs olígon ésti tò zên — *Life is short* | A4 C#5 E5 D5 C#5 D5 C#5 A4 B4 G4 |
| 4 | tò télos ho khrónos apaiteî — *Time takes its toll* | A4 C#5 B4 D5 E5 C#5 A4 A4 A4 F#4 E4 |

![pitches](figures/03-pitches.png)

**Figure 3.** Pitch use. A4 is the most held note; E appears at both ends of the range, so the song is built around A and E.

## 4. Checks

| Check | Result |
|---|---|
| Notes on the stone vs. notes in the published transcription | 37 / 37 |
| Total length | 48 eighth-notes = 4 lines × 12 |
| Range | exactly one octave |

The four lines each fill 12 eighth-notes, which is what the regular rhythm of the text predicts.

## 5. Community review

| Objection | Response |
|---|---|
| "It's just decoration." | The letters sit only above the sung lines, never above the dedication, and every one of them matches a pitch sign of Greek notation. |
| "Nobody knows how it really sounded." | The pitches and lengths are written on the stone. The instrument, tuning and tempo are not, so those are choices. |
| "Why a lyre?" | It was the everyday string instrument of the time. A voice would be more accurate; the stone was not available to sing. |
| "Can it play my gravestone?" | Only if someone carved notes on it. |

## 6. Limitations

- The tempo (♪ = 0.38 s) and the instrument are assumptions.
- A few signs are worn; for those, the position on the stone was taken from the published transcription rather than read from the photo.
- The back of the column in the film is filled with generated marble: the photographs show only the inscribed side.
- The song is shown a fourth above its original pitch, as in most modern transcriptions.

## Reproduce it

```bash
pip install -r requirements.txt
python analysis/read_stone.py        # data/notes.csv + media/melody.wav
python figures/make_figures.py       # figures 1-3
# the film: see film/README.md
```

## FAQ

**Is the song real?** Yes. It is the Seikilos epitaph, the oldest complete surviving musical composition.

**Who was Seikilos?** We only know his name, from the stone. The last line reads "Seikilos Euter…", which may name Euterpe.

**Why is it carved on a column?** It is a grave or memorial marker. The first lines say: "I am an image and a stone. Seikilos placed me here as a long-lasting sign of undying memory."

**Can I sing it?** Yes. `data/notes.csv` has every note and length.

## Statements

**Data.** Note table, lyrics and sign mapping are in `data/`.
**Images.** Nationalmuseet detail photo, CC BY-SA 3.0; gallery photo by Artem.G, CC BY-SA 4.0 (Wikimedia Commons). Derived images in this repository are shared under the same licence.
**Code.** MIT.
**Conflicts of interest.** None. The stone did not ask for royalties.

## References

1. Wikipedia contributors. *Seikilos epitaph.* (Find-spot, date, notation, pitch centres.)
2. National Museum of Denmark. Seikilos stele, inv. 14897 (collection record).
3. Pöhlmann, E. & West, M. L. (2001). *Documents of Ancient Greek Music.* Oxford University Press, pp. 88–91.
4. Wikimedia Commons. *Seikilos.mid* (note sequence and durations).

---

<sub>ASTRA 6.3 / GPT-6.3 is a staged concept used for entertainment content. The film and this repository were made by a person with ordinary tools; the stone, the notes and the sources are real.</sub>
