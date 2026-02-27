# Napkin2iReal Changelog

All notable changes to the extraction and generation pipeline are documented here.

---

## [2026-01-20] - Prompt & Pipeline Optimization

### Added
- **Temperature = 0**: Set `temperature=0` in `workflow_extractor.py` for deterministic, consistent outputs. This eliminates random variation between runs of the same image.

- **Image Preprocessing Pipeline**: New `image_preprocessor.py` with:
  - Grayscale conversion (reduces file size, removes color noise)
  - CLAHE contrast enhancement (improves text/symbol visibility)
  - Light denoising (h=7, preserves detail while reducing artifacts)
  - Smart resize (max 1536px, optimal for Gemini Vision token cost)
  - JPEG compression at quality 88

- **Integrated Preprocessing into Telegram Bot**: Images are now automatically optimized before being sent to Gemini.

- **COUNT BAR LINES FIRST (Section 6)**: Added mandatory bar-counting step to prompt:
  - Assume bar lines at left/right edges of handwritten charts
  - Default 4 bars per line, 4 beats per bar
  - Count chords per bar before applying spacing rules

- **SLASH CHORDS vs MAJOR TRIANGLES (Section E)**: Added to prevent F△ being misread as C7/F:
  - Triangle (△) = Major chord (^)
  - Slash (/) with bass note = Slash chord
  - Decision rule for distinguishing the two

### Changed
- **Prompt externalized**: Moved extraction prompt to `extraction_prompt.json` for easy testing/iteration

### Dependencies Added
- `opencv-python` - Image preprocessing
- `numpy` - Array operations for OpenCV
- `pillow` - Image format handling

---

## [2026-01-20] - Initial Telegram Lab Setup

### Added
- `telegram_bot.py` - Telegram bot orchestrator (Workflow C)
- `workflow_extractor.py` - Gemini-based grid extraction (Workflow A)
- `workflow_generator.py` - iReal Pro string generation (Workflow B)
- Basic error handling and token usage logging

---

## Planned Changes (Not Yet Implemented)

### Split Architecture (Deterministic Spacing)
- Model outputs structured `bars` array with `{chord, beat}` objects
- Python handles all spacing deterministically
- See `directives/split_architecture_plan.md` for full specification

### Chain of Thought Step
- Model shows explicit bar-counting analysis before final output

### Validation Loop
- Post-processing check for 16-slot structure integrity

### RAG Few-Shot Examples
- Dynamic example injection based on chart type similarity
