# Domain Knowledge: Chord Parsing & Ambiguities

This document captures specific music theory constraints and OCR challenges identified during the research phase. It serves as the "Logic Spec" for the post-processing validation layer.

## 1. The "Flat" Ambiguity
In handwritten charts, the symbol `b` (flat) is visually identical whether it modifies the **Root** or the **Extension**.
- **Root Modifier**: `Eb` (E Flat Major/Dominant).
- **Extension Modifier**: `b9` (Flat 9 extension).

### Critical Distinction Cases
| Input String | Meaning | Theory Interpretation | Risk of OCR Error |
| :--- | :--- | :--- | :--- |
| **`Eb9`** | **E-Flat Dominant 9th** | Root: `Eb`, Qual: `Dom`, Ext: `9` | Mistaking for `E7(b9)` (E Dom, flat 9). |
| **`E7b9`** | **E Dominant 7th (flat 9)** | Root: `E`, Qual: `Dom`, Ext: `b9` | Mistaking for `Eb9` (E-flat Dom 9). |
| **`B7b9`** | **B Dominant 7th (flat 9)** | Root: `B`, Qual: `Dom`, Ext: `b9` | Mistaking for `Bb7` or `Bb9`. |
| **`Bb79`** | **Invalid / Ambiguous** | Likely `Bb9` or `Bb7(b9)`? | Needs probabilistic correction. |

## 2. Parsing Logic Rules
To parse these correctly, we cannot rely solely on the Vision model's raw string output. We need a logic layer (Regex/Grammar) that enforces standard jazz nomenclature:

1.  **Left-Associativity for Roots**: A `b` or `#` appearing immediately after a note letter (A-G) *without a number in between* is **always** a Root modifier.
    *   `Db...` -> Root is Db.
    *   `D7...` -> Root is D.
2.  **Separator Logic**: Extensions with accidentals usually follow a 7 or a specific formatting (parentheses).
    *   `E7b9` -> Root E, 7th is implied, b9 is extension.
    *   `Eb9` -> Root Eb, 9 implies 7 is present, 9 is natural.
3.  **"Impossible" Syntax Filtering**:
    *   `Bb79` is non-standard. A validator should flag this for human review or autocorrect to `Bb9` based on visual probability.

## 3. Implementation Strategy
*   **Validator Library**: Use `chordparser` (Python) to attempt to parse the string. If it fails or returns a "weird" chord (e.g., B with both flat and natural intervals), flag it.
*   **Prompt Engineering**: Explicitly instruct Gemini: *"Be extremely careful with accidentals. 'Eb9' is E-Flat. 'E7b9' is E Natural with a flat 9."*
