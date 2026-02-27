# Napkin2iReal: Technical Deep Dive & Learnings

This document aggregates learnings from the `ireal-reader` and `pyRealParser` codebases, combined with user insights from previous n8n workflow attempts.

## 1. Grid & Layout Constraints
iReal Pro charts are base on a strict **linear grid system**, despite how they appear in the app.
- **Lines per Page**: Multiple lines (systems) are supported.
- **Spaces per Line**: A single iReal Pro line ALWAYS contains **16 specific character slots**.
- **Bars per Line**: Usually **4 bars**.
- **Slots per Bar**: $16 / 4 = 4$ slots per bar.
- **Chord Placement**: 
    - **Beat 1**: Slot 1.
    - **Beat 2**: Slot 2.
    - **Beat 3**: Slot 3.
    - **Beat 4**: Slot 4.
- **Filler Token**: `XyQ` is the mandatory filler for empty slots. If a bar has 1 chord on beat 1, the string would be `C XyQ XyQ XyQ`.

## 2. Advanced Notation Tokens
| Token | Meaning | Note |
| :--- | :--- | :--- |
| `W` | **Invisible Chord** | Anchors a slash chord when the main chord is hidden. |
| `p` | **Slash/Pause** | Repeats the previous chord (often used for beat repeats). |
| `n` | **No Chord** | Explicitly "N.C.". |
| `===` | **Song Separator** | Joins multiple songs into a single playlist string. |
| `r` | **Repeat 2 Bars** | Logic: Double repeat symbol. |
| `x` / `cl` | **Repeat 1 Bar** | Logic: Single repeat symbol. |

## 3. Music Data Lifecycle: The Generator's Perspective
To build a generator (The "Execution" part of Napkin2iReal):

### A. The Schema
We should aim for a JSON structure that the LLM can easily output:
```json
{
  "metadata": { "title": "...", "composer": "...", "key": "...", "style": "..." },
  "grid": [
    ["C^7", "XyQ", "A-7", "XyQ"], 
    ["D-7", "XyQ", "G7", "XyQ"]
  ]
}
```

### B. Serialization Steps
1.  **Row Construction**: Map each measure to its 4-slot representation.
2.  **Line Construction**: Group 4 measures together.
3.  **Token Insertion**: Inject `*A`, `{`, `}` etc. *between* or *at* the start of the 16-slot lines.
4.  **Flat String**: Join everything into one giant string.
5.  **Obfuscation**: Apply the `obfusc50` symmetric swap.
6.  **URI Wrap**: Add `irealb://` and protocol prefix `1r34LbKcu7`.

## 5. Symbol Cheat Sheet for LLM Prompting
When instructing a Vision model, we should provide this mapping:

| Meaning | iReal Token | Note |
| :--- | :--- | :--- |
| **Bar Line** | `|` or `LZ` | `LZ` is common in older strings. |
| **Double Bar (Start)** | `[` | |
| **Double Bar (End)** | `]` | |
| **Final Bar** | `Z` | |
| **Empty Slot** | `XyQ` | Must be used to maintain 16-slots/line. |
| **Section Marker** | `*A`, `*B`, etc. | Place immediately before the bar. |
| **Repeat Measure** | `x` or `cl` | `x` is the standard "repeat previous bar". |
| **Repeat 2 Measures** | `r` | |
| **No Chord** | `n` | Displayed as N.C. |
| **Small Spacer** | `,` | Used for fine-tuning layout. |
| **Slash Symbol** | `p` | Repeats the previous chord (beat repeat). |

## 6. Challenges & Edge Cases
- **Handwriting Variability**: Vision models may misinterpret "b" (flat) as "6" or "h" (half-diminished) as something else.
- **Vertical Alignment**: Some charts have chords printed above/below. iReal Pro is strictly linear.
- **Repetition Logic**: Correctly placing `{ }` and the `N1`, `N2` markers is critical for the iReal Pro player to work.
- **Chunk Boundaries**: The `obfusc50` swap operates on 50-char blocks. If a chord name spans a 50-char boundary (e.g. at index 49 and 50), the scrambler could theoretically split it, although iReal's format usually spaces tokens such that this isn't an issue.
