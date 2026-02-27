# Final Architecture Recommendations

## 1. Modular Agentic Workflows
Refactoring the "Monolithic Bot" into discrete, containerizable workflows.

### Workflow A: Extraction (Image -> JSON)
- **Input**: Image URL/Buffer.
- **Agent**: Gemini 2.0 Flash (with 2.5 Flash Fallback).
- **Tooling**: `staff_slicer.py` (Horizontal Projection).
- **RAG Integration**: Fetches "Gold Standard" JSON examples from Supabase based on classification.
- **Output**: Standardized JSON Grid.

### Workflow B: Generation (JSON -> iReal)
- **Input**: Standardized JSON Grid.
- **Tooling**: `pyrealpro` wrapper.
- **Output**: `irealb://` URI and HTML snippet.

### Workflow C: Delivery (Orchestrator)
- **Input**: User Message (Telegram) OR Webhook (React Frontend).
- **Logic**: 
    1. Check Credits (Supabase).
    2. Call Workflow A (Extract).
    3. Call Workflow B (Generate).
    4. **Credits**: Mock logic for now (RazorPay not integrated).
    5. **Error Handling**: On failure, trigger **Workflow D (Error Logger)** which streams data to Google Drive/Sheets.
    6. Send Result.

### Workflow D: Error Logging (Agentic)
- **Input**: Error Metadata + Image.
- **Destination**: Google Drive (Images) + Google Sheets (Metadata).
- **Reasoning**: Keeps Supabase clean; maintains existing prototype workflow.
- **Future**: Replace this workflow with Supabase/Postgres if needed.

## 2. Frontend Integration (React/Vite + Supabase)
- **Repo**: `Napkin2iReal_Frontend` (Cloned).
- **Auth**: Already handles Supabase Auth. We will reuse the `users` table.
- **Credits**: 
    - **Current State**: "Coming Soon" placeholder. RazorPay NOT integrated.
    - **Logic**: We will build the backend hook `deduct_credit(user_id)` but leave it in "Test Mode" (always returns True) until RazorPay is live.
- **API**: The Python Backend will expose a FastAPI/Modal Webhook endpoint `POST /process` that the React frontend calls.

## 3. RAG Strategy (Supabase)
- **Storage**: Supabase Vector Store (`pgvector`).
- **Content**: ~50-100 "Gold Standard" examples (Image Embeddings + Correct JSON).
- **Retrieval**: When a new image comes in, embed it and find the 3 most visually similar valid examples to inject into the Context Window.
- **Management**: A separate `admin_rag_workflow.py` to upload/update confirmed good charts.

## 4. Error Logging Workflow (Google Drive)
**Requirement**: "Log errors to Google Drive/Sheets (like current prototype)."
- **Mechanism**: Dedicated Agentic Workflow (`workflow_error_logger.py`).
- **Tech Stack**: `gspread` (Sheets) + `google-api-python-client` (Drive).
- **Action**:
    - **Failure**: The Orchestrator calls this workflow asynchronously.
    - **Input**: Image Buffer + Error JSON.
    - **Output**: Writes to Sheets Row + Uploads image to Drive Folder.

## 5. Legacy Data Migration
**Source**: User Metrics (Google Drive/Sheets).
- **Drive Folder**: `1aUJp2vFoLP_Y7ZAQgz7_PvIvfibK6wVC` (Raw Images).
- **Spreadsheet**: `1jyUummbS8L5xED47GaQ5fstp0nzNeDl7` (Execution Logs).
- **Action**: 
    1. **Ingest**: Script to read the Sheet, match entries to Drive images.
    2. **Embed**: Use Gemini to vectorize valid charts.
    3. **Populate**: Fill `supabase.charts_archive` with this historical data to jumpstart the RAG system.

## 6. Deployment (Serverless Containers)
- **Platform**: Modal (or similar Python-native serverless).
- **Structure**: Each Workflow (A, B) is a separate Model Function.
- **Benefits**: Independent scaling, easy updates to just the "Extractor" without breaking the "Generator".

## 4. Updates Required
- [ ] **Directives**: Create `directives/napkin2ireal_protocol.md` to canonically document this 3-workflow architecture.
- [ ] **Implementation Plan**: implementation_plan.md needs to be split into these modular phases.
- [ ] **Tech Stack**: Add `supabase` (Python client) to requirements.

**Recommendation**: Approve this modular split before we write a single line of code. It will save massive refactoring time later.
