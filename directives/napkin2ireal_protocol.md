Napkin2iReal Protocol: Architecture & Operational Rules
=======================================================

1. Core Philosophy: The Modular Pipeline
----------------------------------------

To move from "Monolithic Prototype" to "Scalable Product," we strictly separate
concerns into three discrete workflow layers. This allows us to upgrade the
"Extractor" or "Generator" independently.

2. The 3-Layer Workflow Architecture
------------------------------------

### Workflow A: Extraction (Image -\> JSON)

The "Eyes" of the system. \* **Input**: Image Buffer (or URL). \* **Model
Strategy**: \* **Primary**: **Gemini 2.0 Flash** (\$0.10/1M). Fast, logical. \*
**Fallback**: **Gemini 2.5 Flash** (\$0.15/1M). Use if 2.0 fails confidence
checks or structural validation. \* **Mechanism**: 1. **Pass 1 (Classify &
Read)**: Identify if it's a valid chart and attempt 16-bar grid extraction. 2.
\* **Output**: Standardized JSON Grid (Strict Schema).

### Workflow B: Generation (JSON -\> iReal)

The "Hands" of the system. \* **Input**: Standardized JSON Grid (from Workflow
A). \* **Tooling**: `pyrealpro` wrapper or probably internal binary parser
created from previous successful workflow examples of this which we have. \*
**Logic**: Maps JSON chord tokens to iReal Pro formatting standards. \*
**Output**: `irealb://` URI and HTML snippet.

### Workflow C: Delivery (Orchestrator)

The "Brain" that connects users to the pipeline. \* **Phase 1 (The Lab)**:
Telegram Bot. \* Receives Photo -\> Calls Workflow A -\> Calls Workflow B -\>
Replies with File. \* **No Auth/Payments** initially. Open beta for data
gathering. \* **Phase 2 (Production)**: React Frontend + API. \* **Auth**:
Supabase Auth (reusing `users` table). \* **Credits**: Supabase DB check. (Mock
"deduct" function until RazorPay integration). \* **Error Handling**: If A or B
fails, trigger **Workflow D**.

### Workflow D: Agentic Error Logging

-   **Trigger**: Any exception in A, B, or C.

-   **Destination**:

    -   **Images**: Google Drive Folder (Preserve raw data for training).

    -   **Metadata**: Google Sheets (Log error type, model used, user ID).

-   **Goal**: Zero-maintenance "Red Flag" system.

### Workflow E: Auth & Credits

-   **Phase 1 (The Lab)**:

    -   **Status**: Mock / Test Mode.

    -   **Logic**: Allow all requests. Log usage but do not block.

-   **Phase 2 (Production)**:

    -   **Source of Truth**: `Napkin2iReal_Frontend` Supabase `users` table.

    -   **Logic**:

        1.  Receive `user_id` from Orchestrator.

        2.  Check `credits > 0`.

        3.  Deduct 1 credit on success.

    -   **RazorPay**: Future integration to refill credits via webhook.

3. Technology Stack Recommendations
-----------------------------------

-   **Backend**: Python 3.10+.

-   **Orchestration**: `langgraph` or standard Python `asyncio`.

-   **Database**: Supabase (Postgres + Vector for RAG).

-   **Storage**: Google Drive (Images), Supabase Storage (optional backup).

-   **Models**: Gemini 2.0 Flash (Primary), 2.5 Flash (Fallback).

4. Key Reference Documents
--------------------------

-   **Pricing & Models**:
    [findings/gemini_pricing_matrix.md](findings/gemini_pricing_matrix.md)

-   **OCR & Tooling**: [findings/ocr_research.md](findings/ocr_research.md)

-   **Architecture Decisions**:
    [final_architecture_recommendations.md](final_architecture_recommendations.md)

-   **Implementation Plan**:
    [../research/Napkin2iReal/implementation_plan.md](../research/Napkin2iReal/implementation_plan.md)

-   **Frontend Analysis**: See `Napkin2iReal_Frontend` repo analysis (Step 9).

5. Development Roadmap (Telegram First)
---------------------------------------

1.  **Setup**: Initialize Repo & Environment.

2.  **The Lab (Phase 1)**: Build Telegram Bot for immediate "real world" testing
    of OCR on diverse images (Mock Auth).

3.  **Refinement**: Use "Lab" data to build RAG "Gold Standard" examples.

4.  **Production (Phase 2)**: Expose logic via FastAPI for the React Frontend
    with Real Auth/RazorPay.
