# Split Architecture Implementation Plan

## Overview

This document describes the plan to split responsibilities between the LLM and Python code:
- **LLM's job**: Identify chords and their beat positions (simple, plays to LLM strengths)
- **Python's job**: Apply spacing rules deterministically (removes all probabilistic formatting errors)

---

## Why This Approach

### Current Problems
1. LLM inconsistently applies spacing rules (even with temperature=0)
2. LLM sometimes miscounts spaces
3. Debugging is difficult when LLM does everything

### Benefits of Split Architecture
1. **Deterministic spacing**: Python always produces correct spacing
2. **Simpler LLM task**: Just identify chord + beat position
3. **Debuggable**: Can see exactly what LLM returned vs what Python formatted
4. **Testable**: Can unit test Python formatting logic independently

---

## Phase A: Prompt Changes (`extraction_prompt.json`)

### A1. Add BEAT POSITIONING RULES Section

Add after PART 2 (before PART 3):

```
### PART 2B: BEAT POSITIONING RULES

For each chord in a bar, specify which beat (1, 2, 3, or 4) it falls on.

**DEFAULTS (use unless horizontal positioning clearly contradicts):**
* **1 chord** → Beat 1
* **2 chords** → Beats 1 & 3
* **3 chords** → Look at horizontal spacing:
  - If chords are evenly spread or clustered toward the END → Beats 1, 3, & 4 (~60% of cases)
  - If chords are clustered toward the START or evenly left → Beats 1, 2, & 3 (~40% of cases)
* **4 chords** → Beats 1, 2, 3, & 4

**HOW TO DETERMINE BEAT POSITION:**
Divide the bar visually into 4 equal horizontal zones (left to right = beats 1, 2, 3, 4).
Place each chord in the zone where its LEFT EDGE begins.

**DEVIATIONS (only when visually CLEAR):**
* Both chords clustered on RIGHT → Beats 3 & 4
* Both chords clustered on LEFT → Beats 1 & 2
* Clear empty space at start (rest on beat 1) → Start from beat 2
* Rest symbol (𝄽) at a position → Leave that beat empty

**When in doubt, use the default.**
```

### A2. Change OUTPUT FORMAT

Replace current output format with:

```
### PART 6: OUTPUT FORMAT

Return **RAW JSON ONLY**. Do not use Markdown blocks.

{
  "title": "String",
  "composer": "String",
  "style": "String",
  "key": "String",
  "tempo": Number (Optional, 40-360),
  "time_signature": "4/4",
  "structure": {
    "start_repeat": true/false,
    "end_repeat": true/false,
    "coda": false,
    "segno": false
  },
  "bars": [
    [{"chord": "F6", "beat": 1}],
    [{"chord": "Eh", "beat": 1}, {"chord": "A7", "beat": 3}],
    [{"chord": "D-7", "beat": 1}],
    [{"chord": "C-7", "beat": 1}, {"chord": "F7", "beat": 3}],
    [{"chord": "Bb^", "beat": 1}],
    [{"chord": "Ah", "beat": 1}, {"chord": "D7", "beat": 3}],
    [{"chord": "G-7", "beat": 1}, {"chord": "C7", "beat": 3}],
    [{"chord": "F^", "beat": 1}]
  ]
}

**BARS ARRAY RULES:**
* Each bar is an array of chord objects
* Each chord object has: {"chord": "ChordSymbol", "beat": 1-4}
* Use iReal chord notation (^, -, h, o, +, etc.)
* Empty bars (rests) = empty array: []
* Simile marks = [{"chord": "x", "beat": 1}]
```

---

## Phase B: Extractor Changes (`workflow_extractor.py`)

### B1. Update Response Parsing

```python
def extract_grid(self, image_path: str) -> Dict[str, Any]:
    # ... existing code ...
    
    # Parse new format
    data = json.loads(response.text)
    
    # Validate bars array exists
    if "bars" not in data:
        return {"error": "No bars array in response"}
    
    # Validate each bar has proper structure
    for i, bar in enumerate(data["bars"]):
        for chord_obj in bar:
            if "chord" not in chord_obj or "beat" not in chord_obj:
                return {"error": f"Invalid chord object in bar {i+1}"}
            if chord_obj["beat"] not in [1, 2, 3, 4]:
                return {"error": f"Invalid beat position in bar {i+1}"}
    
    return data
```

### B2. Add Debug Logging

```python
# Log raw bar data for debugging
logging.info(f"Extracted {len(data['bars'])} bars:")
for i, bar in enumerate(data["bars"]):
    chords_str = ", ".join([f"{c['chord']}@{c['beat']}" for c in bar])
    logging.info(f"  Bar {i+1}: [{chords_str}]")
```

---

## Phase C: Generator Changes (`workflow_generator.py`)

### C1. New Function: `format_bar()`

```python
def format_bar(bar_chords: list) -> str:
    """
    Converts a list of {chord, beat} objects into a 4-slot iReal bar string.
    
    Args:
        bar_chords: List of {"chord": "X", "beat": N} objects
        
    Returns:
        4-character bar string with proper spacing
        
    Examples:
        [{"chord": "F6", "beat": 1}] → "F6   " (chord + 3 spaces = 4 slots)
        [{"chord": "Eh", "beat": 1}, {"chord": "A7", "beat": 3}] → "Eh A7 "
        [{"chord": "C-7", "beat": 1}, {"chord": "F7", "beat": 2}] → "C-7F7  "
    """
    # Initialize 4 slots as None
    slots = [None, None, None, None]
    
    # Place chords in their beat positions
    for item in bar_chords:
        beat_idx = item["beat"] - 1  # Convert 1-indexed to 0-indexed
        slots[beat_idx] = item["chord"]
    
    # Apply spacing based on pattern
    return _apply_spacing(slots)


def _apply_spacing(slots: list) -> str:
    """
    Applies iReal Pro spacing rules based on which slots are occupied.
    
    Spacing rules:
    - 1 chord (beat 1): "Chord   " (chord + 3 spaces)
    - 2 chords (beats 1,3): "Chord Chord " (space between, space after)
    - 2 chords (beats 1,2): "ChordChord  " (no space between, 2 after)
    - 3 chords (beats 1,3,4): "Chord ChordChord"
    - 3 chords (beats 1,2,3): "ChordChordChord "
    - 4 chords: "ChordChordChordChord"
    """
    occupied = [(i, slots[i]) for i in range(4) if slots[i] is not None]
    
    if len(occupied) == 0:
        # Empty bar (rest)
        return "    "
    
    elif len(occupied) == 1:
        # 1 chord
        chord = occupied[0][1]
        return f"{chord}   "[:4].ljust(4)
    
    elif len(occupied) == 2:
        # 2 chords - determine pattern
        beats = [o[0] for o in occupied]
        chords = [o[1] for o in occupied]
        
        if beats == [0, 2]:  # Beats 1 & 3
            return f"{chords[0]} {chords[1]} "[:4].ljust(4)
        elif beats == [0, 1]:  # Beats 1 & 2
            return f"{chords[0]}{chords[1]}  "[:4].ljust(4)
        elif beats == [2, 3]:  # Beats 3 & 4
            return f"  {chords[0]}{chords[1]}"[:4].ljust(4)
        else:
            # Other patterns - concatenate with minimal spacing
            return f"{chords[0]} {chords[1]} "[:4].ljust(4)
    
    elif len(occupied) == 3:
        # 3 chords - determine pattern
        beats = [o[0] for o in occupied]
        chords = [o[1] for o in occupied]
        
        if beats == [0, 2, 3]:  # Beats 1, 3, 4
            return f"{chords[0]} {chords[1]}{chords[2]}"[:4].ljust(4)
        elif beats == [0, 1, 2]:  # Beats 1, 2, 3
            return f"{chords[0]}{chords[1]}{chords[2]} "[:4].ljust(4)
        else:
            # Other patterns
            return "".join(chords)[:4].ljust(4)
    
    else:  # 4 chords
        chords = [o[1] for o in occupied]
        return "".join(chords)[:4]
```

### C2. New Function: `build_music_string()`

```python
def build_music_string(grid_data: dict) -> str:
    """
    Builds the complete iReal Pro music string from structured bar data.
    
    Args:
        grid_data: Dict with 'bars', 'structure', 'time_signature', etc.
        
    Returns:
        Complete iReal Pro music string
    """
    music = ""
    
    # 1. Add time signature header
    time_sig = grid_data.get("time_signature", "4/4")
    music += f"[T{time_sig.replace('/', '')}"
    
    # 2. Add start repeat if present
    structure = grid_data.get("structure", {})
    if structure.get("start_repeat"):
        music += "{"
    
    # 3. Process each bar
    bars = grid_data.get("bars", [])
    for i, bar in enumerate(bars):
        music += "|"
        music += format_bar(bar)
    
    # 4. Add ending
    if structure.get("end_repeat"):
        music += "}"
    else:
        music += "]"
    
    return music
```

### C3. Update `generate_ireal_string()`

```python
def generate_ireal_string(self, grid_data: dict) -> dict:
    """
    Generates the complete iReal Pro package from grid data.
    """
    # Check if we have new structured format or legacy string format
    if "bars" in grid_data:
        # New structured format - use deterministic formatting
        music = build_music_string(grid_data)
    else:
        # Legacy format - use music string directly
        music = grid_data.get("music", "")
    
    # Build the rest of the iReal URL...
    # (existing URL generation code)
```

---

## Phase D: Testing Plan

### D1. Unit Tests for `format_bar()`

```python
def test_format_bar():
    # 1 chord on beat 1
    assert format_bar([{"chord": "C^", "beat": 1}]) == "C^   "
    
    # 2 chords on beats 1 & 3
    assert format_bar([{"chord": "C-7", "beat": 1}, {"chord": "F7", "beat": 3}]) == "C-7 F7 "
    
    # 2 chords on beats 3 & 4
    assert format_bar([{"chord": "A7", "beat": 3}, {"chord": "D7", "beat": 4}]) == "  A7D7"
    
    # 3 chords on beats 1, 3, 4
    assert format_bar([
        {"chord": "C", "beat": 1},
        {"chord": "F", "beat": 3},
        {"chord": "G", "beat": 4}
    ]) == "C  FG"
    
    # Empty bar
    assert format_bar([]) == "    "
```

### D2. Integration Test

1. Send known chart image to bot
2. Capture raw `bars` array from extractor
3. Verify formatted output matches expected iReal string
4. Import into iReal Pro and verify display

---

## Implementation Order

| Step | Description | Effort |
|------|-------------|--------|
| 1 | Add BEAT POSITIONING RULES to prompt | 10 min |
| 2 | Change OUTPUT FORMAT in prompt | 10 min |
| 3 | Update `workflow_extractor.py` parsing | 15 min |
| 4 | Implement `format_bar()` in generator | 30 min |
| 5 | Implement `build_music_string()` | 20 min |
| 6 | Update `generate_ireal_string()` | 10 min |
| 7 | End-to-end testing | 30 min |
| **Total** | | **~2 hours** |

---

## Rollback Plan

If split architecture causes unexpected issues:
1. Keep the old `"music": "String"` output format in prompt as fallback
2. Generator checks for `bars` array first, falls back to `music` string
3. Can revert prompt changes without code changes

---

## Success Criteria

1. ✅ Same image produces identical output every time
2. ✅ All spacing follows 16-slot grid rules
3. ✅ Edge cases (beats 2&4, beats 1&2, rests) handled correctly
4. ✅ No more "F^ → C7/F" type errors
5. ✅ Debuggable: can see exact chord/beat data from LLM
