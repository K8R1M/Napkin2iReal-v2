## 1. Directive
**Objective**: Build a modular, serverless "Snapshot to iReal Pro" engine.
**Core Philosophy**: "Unified Processor" (Gemini 2.0 Flash) + "Modular Architecture".

## Napkin2iReal Implementation Plan (Modular / Telegram Lab)

## References & Context
*   **Protocol Directive**: [`../../directives/napkin2ireal_protocol.md`](../../directives/napkin2ireal_protocol.md)
*   **Research Findings**: [`../research/Napkin2iReal/findings/ocr_research.md`](../research/Napkin2iReal/findings/ocr_research.md), [`../research/Napkin2iReal/findings/gemini_pricing_matrix.md`](../research/Napkin2iReal/findings/gemini_pricing_matrix.md)
*   **Architecture**: [`../research/Napkin2iReal/final_architecture_recommendations.md`](../research/Napkin2iReal/final_architecture_recommendations.md)

## Phase 1: The "Lab" (Telegram Protocol)
**Goal**: Establish a high-volume testing ground to perfect the Gemini 2.0 extraction logic before building the web frontend.

### 1.1 Infrastructure Setup
- [ ] **Repository**: Initialize `Napkin2iReal_Backend` (Python/FastAPI).
- [ ] **Environment**: Set up `requirements.txt` (`google-generativeai`, `python-telegram-bot`, `supbask-py`, `modal`, `gspread`).
- [ ] **Secrets**: Configure `.env` with `TELEGRAM_BOT_TOKEN`, `SUPABASE_URL`, `SUPABASE_KEY`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`.
- [ ] **Technical Directive**: All new library installations must be explained to the USER and justified (alternative vs recommendation) before execution.

### 1.1b Tech Stack Justification
- **`gspread`**: Chosen for Phase 1.5 (Error Logging) for its high-level abstraction of the Google Sheets API, reducing boilerplate and increasing reliability.
- **`python-telegram-bot`**: Standard for Workflow C.
- **`vertexai` (google-cloud-aiplatform)**: Required to utilize GCP Vertex AI credits and enterprise quotas.

### 1.2 Workflow A: The Extractor (Gemini 2.5)
- [ ] **Script**: Create `execution/workflow_extractor.py`.
- [ ] **Logic**:
    - Input: Image Buffer.
    - Pass 1: Gemini 2.5 Flash Lite -> Classify & Attempt Grid Extraction (Fastest/Cheapest).
    - Pass 2 (Retry): If confidence < 90% or parsing fails, retry with Gemini 2.5 Flash.
- [ ] **Output**: Validated JSON Grid object.

### 1.3 Workflow B: The Generator (iReal)
- [ ] **Script**: Create `execution/workflow_generator.py`.
- [ ] **Logic**:
    - Input: JSON Grid.
    - Tooling: `pyrealpro` (or custom string builder).
    - Transformation: Map JSON fields to `irealb://` string format.
    - Output: HTML Snippet (for clickable link) + Raw URI.

### 1.4 Workflow C: The Orchestrator (Telegram Bot)
- [ ] **Script**: Create `execution/telegram_bot.py`.
- [ ] **User Flow**:
    1. User sends Photo.
    2. Bot sends "Processing..." (Action: `ChatAction.TYPING`).
    3. Bot calls **Workflow A** (Extract).
    4. Bot calls **Workflow B** (Generate).
    5. Bot replies with: "Title: [Name]\nComposer: [Name]\n[Click to Import](irealb://...)"
- [ ] **Error Handling**:
    - Catch exceptions.
    - Reply: "I missed that one. Logging for review."
    - Async Call: **Workflow D**.

### 1.5 Workflow D: Agentic Error Logger
- [ ] **Script**: Create `execution/workflow_error_logger.py`.
- [ ] **Logic**:
    - Upload failed image to Google Drive (`raw_errors/`).
    - Append metadata (User ID, Timestamp, Error Msg) to Google Sheet (`Error Logs`).

### 1.6 Workflow E: Auth & Credits
- [ ] **Script**: Create `execution/workflow_auth.py`.
- [ ] **Logic**:
    - **Phase 1 (Lab)**: Mock System.
        *   Accept any `user_id`.
        *   Return `True` (Unlimited Credits) for beta testers.
    - **Phase 3 (Production - Web)**:
        *   **Source of Truth**: The `Napkin2iReal_Frontend` repo's existing Supabase `users` table.
        *   **Check**: Query `users.credits`.
        *   **Deduct**: Decrement credit count on success.
        *   **RazorPay (Future)**: Webhook fills this bucket.

---

## Phase 2: RAG & Refinement (The "Golden" Context)
**Goal**: Use data from Phase 1 to build a dynamic few-shot system.
- [ ] **Dataset**: Curate 50 "perfect" examples from the Lab.
- [ ] **Vector Store**: Upload examples to Supabase `vectors`.
- [ ] **Retrieval Hook**: Update **Workflow A** to fetch 3 similar charts before prompting Gemini.

---

## Phase 3: Production (Web API)
**Goal**: Expose the perfected logic to the React Frontend.
- [ ] **Reference**: See `Napkin2iReal_Frontend` GitHub analysis for existing Auth structure.
- [ ] **API Endpoint**: Convert `telegram_bot.py` logic into `main.py` (FastAPI).
    - `POST /process_image`
- [ ] **Auth Integration**: Connect **Workflow E** to real Supabase `users` table utilized by the frontend.
- [ ] **Payments**: RazorPay Integration (credits purchase).

## 4. Configuration
**Secrets** (`.env`):
```bash
TELEGRAM_BOT_TOKEN="..."
GOOGLE_APPLICATION_CREDENTIALS="..." # Vertex AI + Drive/Sheets Scopes
SUPABASE_URL="..."
SUPABASE_KEY="..."
```
