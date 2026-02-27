# Project Context: Napkin2iReal

## Goal
Build an agentic workflow that converts images of music chord charts (handwritten or from "Real Books") into the `iReal Pro` format (HTML/URI).

## Background & Previous Workflow (n8n)
- **Workflow**: Image -> Gemini (Vision) -> System Prompt -> JSON (un-obfuscated) -> JSON Parser -> HTML Generator.
- **JSON Fields**: `title`, `composer`, `style`, `key`, `bpm`, `repeats`, and a structured `chord_sequence` (including markers like `*A`, `*B` and repeats `N1`, `N2`).
- **Accuracy**: Achieved 70-90% but suffered from formatting and positioning errors.

## Key Technical Lessons Learned
- **The 16-Slot Grid**: Each line in iReal Pro consists of exactly **16 spaces/slots**. 
- **The 4-Bar Standard**: Most charts use **4 bars per line**, meaning **4 slots per bar**.
- **Chord Positioning**:
    - **1 Chord/Bar**: Placed on the **1st beat/slot**.
    - **2 Chords/Bar**: Placed on the **1st and 3rd beats**.
    - **3 Chords/Bar**: Example placement on **1st, 3rd, and 4th beats**.
- **Space-Taking Objects**: Chords consume a slot, but certain markers (like section markers `*A`) do **not** take up a space in the 16-slot count.
- **Line Mapping**: Correctly identifying which "line" of the paper corresponds to which "line" in the iReal grid is critical.

## Future Goal: Agentic Workflow
- **Efficiency**: Use the most cost-effective and fastest vision models (e.g., Gemini 1.5 Flash-8B) without sacrificing accuracy.
- **Self-Correction**: Implement an agentic loop that can validate the 16-slot-per-line constraint and self-correct the output before final serialization.
- **Source Variety**: Support handwritten notes, high-quality "Real Book" prints, and diverse handwriting styles.
