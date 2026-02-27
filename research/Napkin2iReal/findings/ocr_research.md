# Napkin2iReal: OCR & OMR Research Findings

This document tracks existing tools, libraries, and datasets that can assist in the Vision-to-Chord conversion process.

## 1. iReal Pro Specific Tooling (Python)
Instead of writing our own scrambler from scratch, we should leverage:
- **[pyrealpro](https://github.com/splendidtoad/pyrealpro)**: A Python library that allows programmatic construction of iReal Pro songs. It handles measures, chords, and presumably the URL formatting.
- **[pyRealParser](https://github.com/drs251/pyRealParser)**: (Already in `.repos/`) Excellent for reverse-validating our generated charts.

### A. [pyrealpro](https://github.com/splendidtoad/pyrealpro) (Python)
- **License**: MIT (Permissive). Safe for commercial use (selling credits).
- **Function**: Programmatic builder for `irealbook://` URIs.
- **Key Modules**: `Song`, `Measure`, `TimeSignature`.
- **Value**: ABSOLUTE GOLD. It abstracts away the obfuscation and formatting logic. We simply feed it `Measure(chords='G7', barline_close=']')` and it handles the rest.
- **Action**: This will be the core of our "Generator" script.

### B. [oemer](https://github.com/BreezeWhite/oemer) (Python/DL)
- **License**: MIT (Permissive). Safe for commercial use.
- **Function**: End-to-end OMR using UNet (Deep Learning).
- **IO**: Image -> MusicXML.
- **Strengths**: Robust to phone-taken/skewed photos. Handles staff line removal and symbol detection.
- **Weakness**: Explicitly states it "probably will not work on hand-written scores".
- **Role**: Primary engine for the **Printed/Professional Chart** pipeline.

### C. [Audiveris](https://github.com/Audiveris/audiveris) (Java)
- **License**: AGPL v3 (Restrictive). 
    - **Commercial Risk**: If we modify/distribute this code, our entire app might need to be open-source.
    - **Usage Strategy**: Use as a standalone "Server-Side Binary" (CLI). Do not link it directly into our codebase. Only read its output (MusicXML). This separation *usually* mitigates AGPL viral effects, but legal caution is advised.
- **Function**: Professional-grade OMR engine.
- **Role**: Fallback/High-Fidelity engine if `oemer` struggles with complex layouts.

### D. [cadenCV](https://github.com/afikanyati/cadenCV) (Python/OpenCV)
- **License**: Unknown (No LICENSE file in repo). 
    - **Risk**: High. "No license" usually means "All Rights Reserved".
    - **Usage Strategy (Adaptation)**: Do NOT use the code directly. Read the implementation of the **Horizontal Projection Staff Detection** (Algorithm described in README Section VI) and re-implement a cleaner version from scratch for our purposes.
- **Function**: Lightweight OMR using traditional Computer Vision.
- **Role**: Blueprint for our "Segmentation" pre-processor.

## 3. Handwritten Music Datasets (For Model Selection/Testing)
To benchmark models, we can use samples from these datasets:
- **HOMUS**: Handwritten Online Musical Symbols.
- **MUSCIMA++**: Large dataset of handwritten music.
- **FAAM**: Focused on 19th-century handwritten annotations.

## 4. Noise Filtering & Layout Parsing (The "Lyric/Note" Problem)
A major challenge is ignoring non-chord elements (lyrics, melodies, dynamics).
- **Technique: Semantic Segmentation**: Use tools like `MeasureDetector` or layout parsers to isolate "Chord Regions" vs. "Staff Regions."
- **Technique: Prompt-Level Exclusion**: Instruct the Vision model to "Skip any characters associated with melodic staves or lyric lines."
- **Technique: Note Deletion**: If using a hybrid OMR approach, we can programmatically filter out MusicXML elements that are not `<harmony>` or `<direction>` tags.

## 5. Preprocessing & Augmentation
Improving accuracy for "slanted" or "noisy" charts:
- **[python-ocr-preprocessing](https://github.com/neonwatty/python-ocr-preprocessing)**: Denoising, deskewing, and binarization.
- **Segmentation**: Using OpenCV to detect grids/rectangles in MuseScore-style charts to isolate measures before OCR.

### E. Cost & Performance Assessment (User Requirements)
You raised critical concerns about **Speed** (10-30s SLA) and **Cost** (Serverless Compute).

| Tool | Speed (Est.) | Compute Cost (Serverless) | Recommendation |
| :--- | :--- | :--- | :--- |
| **AudiVeris** | **Slow** (1-3 min) | **High**. Java JVM cold starts are terrible for serverless (AWS Lambda/Cloud Run). Requires persistent RAM. | **REJECT** for "Live" app usage. Use only for batch processing offline. |
| **Oemer** | **Medium** (30s - 3 min) | **High**. Requires TensorFlow/OnnxRuntime + potentially GPU for sub-30s speed. Heavy cold start. | **CONDITIONAL**. Only feasible if we run a "Warm" GPU worker (expensive) or accept >30s latency on CPU. |
| **Gemini 2.0 Flash** | **Fast** (<5s) | **$0.35/1k Charts** | **PRIMARY**. Default "Unified Processor" for dispatching and reading. |
| **Gemini 2.5 Flash** | **Fast** (<5s) | **$0.53/1k Charts** | **FALLBACK**. Use if 2.0 fails confidence check. |

### F. Action Plan
1.  **Discard AudioVeris**: It's too heavy and AGPL is risky.
2.  **Benchmark Oemer vs. Flash**: We need to see if `oemer` is actually faster than 30s on a standard CPU. If it takes 2 minutes, it's useless for a "Snap & Play" UX.
3.  **Code Reuse (CadenCV)**: We will *only* re-implement the "Horizontal Projection" algorithm for finding staff lines. This is purely mathematical and not subject to copyright (unlike the code implementation itself).
