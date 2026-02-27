# iReal Pro Format Analysis

This document summarizes the technical details of the iReal Pro (`irealb://`) format discovered through research in the `ireal-reader` and `pyRealParser` repositories.

## 1. Top-Level Structure
A URI or HTML string can contain a playlist of multiple songs.
- **Protocol**: `irealb://`
- **Song Separator**: `===`
- **Playlist Name**: The last segment after the final `===` (if more than one song exists).

## 2. Song Structure
Each song is composed of fields separated by one or more equal signs (`=`).
- **Standard Sequence**: `[Title]=[Composer]=[Style]=[Key]=[Transpose (Optional)]=[Music Data]=[BPM (Optional)]=[Repeats (Optional)]`

## 3. Music Data & Obfuscation
The "Music Data" part contains the chord chart symbols and is obfuscated.
- **Prefix**: The string always starts with a 10-character prefix: `1r34LbKcu7`.
- **Obfuscation Logic**:
    - The string is processed in chunks of **50 characters**.
    - For each chunk:
        - Swap characters 0-4 with 45-49 (first 5 with last 5).
        - Swap characters 10-23 with 39-26 (chars 10-24 reversed).
    - If the remaining trailing string is < 50 characters, it is left as is.

## 4. Chord & Notation Symbols
Once unscrambled, the string uses specific characters for notation:

### Bar Lines & Layout
- `|`, `LZ`, `K`: Bar line / New measure.
- `[`: Double bar line start.
- `]`: Double bar line end.
- `Z`: Final bar line.
- `XyQ`: Empty space (filler).
- `Y+`: Vertical spacers.
- `cl`: Repeat last measure (becomes `x` in many parsers).
- `,`: Small spacer.

### Repeats & Navigation
- `{`, `}`: Start and end of a repeated section.
- `N1`, `N2`, `N3`: Numbered endings.
- `S`: Segno.
- `Q`: Coda.
- `f`: Fermata.
- `<...>`: Text comments.
- `*A`, `*B`, `*C`: Section markers (Verse, Chorus, etc.).

### Chords
- `A-G`: Root notes.
- `b`, `#`: Accidentals.
- `^7`, `-7`, `7`, `h7`, `o7`: Quality (Major 7, Minor 7, Dominant 7, Half-diminished, Diminished).
- `sus`, `add9`, `+`: Extensions.
- `/`: Slash chords (e.g., `C/G`).
- `n`: No chord (N.C.).
- `p`: Repeat last chord (Slash symbol).
- `W`: Invisible slash chord (used for alignment).

## 5. Reverse-Engineering for Agentic Workflow
To convert an image to iReal format, the agent must:
1. **Extract Chords**: Map OCR detections to the standard chord notation above.
2. **Handle Measures**: Count bar lines and map chords to measures.
3. **Generate Metadata**: Extract Title and Composer.
4. **Scramble**: Apply the `obfusc50` logic in reverse (it is its own inverse) to generate the final string.
5. **Prefix**: Prepend `1r34LbKcu7` to the scrambled music string.
