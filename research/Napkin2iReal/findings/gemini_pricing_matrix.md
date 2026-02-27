| Model | Input Cost (per 1M) | Output Cost (per 1M) | Est. Cost Per 1000 Charts | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Gemini 1.5 Flash-8B** | **$0.0375** | **$0.15** | **$0.13** / 1k | **Dispatcher** (Classification). |
| **Gemini 1.5 Flash** | **$0.075** | **$0.30** | **$0.26** / 1k | **Standard Reader**. Good balance. |
| **Gemini 2.0 Flash** | **$0.10** | **$0.40** | **$0.35** / 1k | **Default Reader**. Smartest Flash. |
| **Gemini 2.5 Flash** | **$0.15** | **$0.60** | **$0.53** / 1k | **Reasoning Heavy**. Hard charts. |
| **Gemini 3.0 Flash** | **$0.50** | **$3.00** | **$2.25** / 1k | **Fallback**. If 2.5 fails. |
| **Gemini 1.5 Pro** | **$7.00** | **$21.00** | **$21.00** / 1k | **Legacy**. Use only for failures. |

*Assumptions per chart: 1500 Input Tokens (Image ~1k + Prompt ~0.5k) + 500 Output Tokens (JSON Schema).*
