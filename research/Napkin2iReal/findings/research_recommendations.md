# Napkin2iReal: Further Research Recommendations

Before moving to the Execution Phase (building the agentic workflow), I recommend investigating the following areas to ensure maximum accuracy and cost-efficiency.
The target is **98-99% accuracy**. We need to benchmark:
- **Gemini 2.0 Flash**: The primary "Workhorse" ($0.10/1M). Good balance of logic/speed.
- **Gemini 2.5 Flash**: Use for "Thinking" capability on hard charts ($0.15/1M).
- **Gemini 3.0 Flash**: Fallback only.
- **OCR-Specialized Models**: Research if NVIDIA's nano models or other document-aware models outperform pure LLMs on slanted, handwritten text.

## 2. Dynamic Few-Shot / "Small RAG"
To maximize accuracy based on the "input style," we should implement a dynamic prompting system:
- **Pass 1 (Unified Classifier/Reader)**: Use Gemini 2.0 Flash to both classify and attempt reading.
- **Pass 2 (Fallback)**: If 2.0 fails confidence checks, route to Gemini 2.5 Flash.

## 3. Repetition & Structural Handling
Specific focus on complex repetition logic found in lead sheets:
- **Endings Logic**: Accurately mapping "First endings" that occupy specific bars (e.g. bars 7-8) vs "Second endings" that replace them. 
- **Empty Bars**: Managing "filler" bars that visually look blank but must be accounted for in the 16-slot grid.

## 4. Documentation Hygiene
- **Consolidation**: Regularly merge ephemeral research notes into master findings files (`ocr_research.md`, `technical_deep_dive.md`).
- **Cleanup**: Delete outdated findings once they are integrated or disproven.
- **Traceability**: Ensure every tool/library decision (Adopt/Reject) is documented with a "Why".
- **Token Usage**: Calculate average token cost per image. Reference [Gemini Pricing Matrix](gemini_pricing_matrix.md) for current rates.

## 5. Testing & Implementation Strategy (Telegram First)
**User Requirement**: Do NOT start the full "App" build yet.
1.  **Phase 1: Telegram Bot (The Lab)**
    - Use a Telegram Bot as the "thin client" to talk to our backend.
    - **Logic**: User sends Photo -> Backend processes (Pass 1 Classify -> Pass 2 Extract -> Pass 3 Generate) -> Bot replies with `irealb://` HTML file.
    - **Goal**: Perfect the OCR/Generation logic without worrying about React/Vercel/Webhooks complexity yet.
2.  **Phase 2: Frontend Integration (Future)**
    - The user has a React/Vite frontend hosted on Vercel.
    - **Transition**: Once the Python backend logic is solid, we will wrap it in an API and plug it into the existing React frontend (replacing the current n8n webhook).

## 5. Cost-Effective Scaling
If we process thousands of charts, cost becomes a factor.
- **Gemini 2.0 Flash**: This is the default. We should test if it's "smart enough" to handle the grid logic.

## 6. Prompt Engineering Strategies
- **Multi-Pass Analysis**: Research the effectiveness of a "Two-Pass" system:
    1. Pass 1: "Identify all vertical/horizontal lines and text blocks."
    2. Pass 2: "Map the text blocks to the grid defined in Pass 1."
- **Few-Shot Prompting**: We should compile 5-10 "Gold Standard" examples (Handwritten Image -> Raw JSON -> Final iReal URI) to include in the prompt.

## 5. Existing "Music OCR" Tooling
- **Audiveris / Photoscore**: Investigate if there are open-source Python libraries that specialize in music OCR (though most focus on standard notation, not lead sheets).
- **Google Cloud Vision / AWS Textract**: Compare their "raw" OCR output against an LLM's vision output for handwritten chord accuracy.
