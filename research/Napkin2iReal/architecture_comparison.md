# Architecture Analysis: Modular (Split) vs. Monolithic

## Overview
The "Modular" proposal splits the bot into 3 discrete workflows:
1.  **Extraction** (Image -> JSON)
2.  **Generation** (JSON -> iReal URI)
3.  **Delivery** (Telegram/Webhook)

## 1. Modular Approach (Recommended)
### Pros
- **Container Reuse**: The `Generation` module (pure Python) is tiny and fast. It can be scaled independently of the heavy `Extraction` module (OpenCV + Gemini).
- **Testability**: You can unit test the "JSON -> URI" logic instantly without burning LLM tokens or needing images.
- **Future Proofing**: When you switch to the React frontend, you just swap the "Delivery" module. The core logic remains untouched.
- **Cost**: If extraction fails, you never pay for the Generation container spin-up (in a Modal context).

### Cons
- **Latency Overhead**: Adding "hops" between functions *can* add ms latency, but with Modal's shared memory/fast networking, this is <50ms.
- **Complexity**: Managing 3 files instead of 1 `bot.py`.

## 2. Monolithic Approach
### Pros
- **Simplicity**: One file `bot.py` does everything. Easier to "hello world".
- **Zero Latency**: No network hops between functions.

### Cons
- **Tangled Logic**: Logic for "Telegram Parsing" gets mixed with "Chord Logic". Hard to debug.
- **Scale Issues**: You have to scale the *entire* bot even if you just wanted to update the URI generation string.
- **Dependency bloat**: Your single container now needs `python-telegram-bot` AND `opencv` AND `pyrealpro`. Slow builds.

## Final Recommendation
**GO MODULAR.** 
The "Separation of Concerns" pays off immediately when you try to debug "Why did this chord fail?" vs "Why did the bot not reply?". 
With the Modular approach, you can run `test_generation.py` in isolation.
