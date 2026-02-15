# LLM Call Analyst Pipeline

## 📌 Overview
This project is a robust data extraction pipeline designed to process customer support transcripts and convert them into structured, queryable JSON data. It leverages **Groq (Llama-3)** for high-speed inference and **Pydantic** for strict schema validation.

The pipeline is built with "production-grade" principles: it handles failures gracefully, logs every step, and ensures no data is processed twice (idempotency).

## 🚀 Features & Engineering Decisions

### 1. **Reliability & Self-Healing**
* **Retry Logic:** The pipeline implements a `while` loop with up to 3 retries per call. If the LLM generates invalid JSON or fails the schema check, it retries automatically.
* **"Force Fix" Mechanism:** During testing, the model occasionally hallucinated the `call_id` (defaulting to example IDs). The pipeline detects this mismatch and auto-corrects the ID before saving, ensuring data integrity.

### 2. **Strict Schema Validation (Pydantic)**
* Unlike simple regex or string parsing, this project uses **Pydantic** models.
* Enums are enforced for fields like `sentiment` (Positive, Negative, Neutral) and `category` (Billing, Tech Support). If the LLM returns "Angry" instead of "Negative", the validation fails, triggering a retry or correction.

### 3. **Idempotency**
* Before processing a call, the system checks if the output JSON already exists in the `outputs/` directory.
* **Benefit:** You can re-run the pipeline 100 times, and it will only process new or failed files, saving time and API costs.

### 4. **Structured Logging**
* Uses `loguru` to create a detailed audit trail in `logs/pipeline.log`.
* Captures success, warnings (schema failures), and errors without cluttering the console.

---

## 🛠️ Setup & Usage

### Prerequisites
* Python 3.10+
* Groq API Key (or OpenAI compatible key)

### Installation
1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd llm-pipeline-creation
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment:**
    Create a `.env` file in the root directory:
    ```ini
    OPENAI_API_KEY=gsk_your_groq_api_key_here
    ```

### Running the Pipeline
To process the dataset (located in `data/sample_calls.json`):

```bash
    python -m src.main
```
## 📊 Evaluation & Observations

I evaluated the pipeline on a dataset of 10 synthesized call transcripts. Below are the key observations based on the requirements:

| Test Question / Criteria | Observation | Result |
| :--- | :--- | :--- |
| **1. Is the Output Valid JSON?** | The model initially returned raw text or markdown blocks. | **Passed** (Solved via System Prompt instructions). |
| **2. Is the Schema Strict?** | The model occasionally missed required fields like `risk_flags`. | **Passed** (Pydantic validation caught these and forced retries). |
| **3. Does it handle Hallucinations?** | The model consistently returned "CALL-0001" for *all* calls, ignoring the input ID. | **Fixed** (Implemented a logic check to overwrite the ID with the correct input ID). |
| **4. Is Sentiment Accurate?** | Tested on "Angry customer with outage". | **Passed** (Correctly identified as `negative`). |
| **5. Are Complex Lists Extracted?** | Tested on calls with multiple actions (Credit + Technician). | **Passed** (Correctly extracted as a list of objects). |
| **6. Idempotency Check?** | Re-ran the script immediately after completion. | **Passed** (Logs show "Skipping CALL-XXX (already exists)"). |
| **7. Risk Flag Identification?** | Tested on a call with "Cancel my subscription". | **Passed** (Flagged as `customer_churn_risk`). |
| **8. Performance/Speed?** | Groq Llama-3-70b processed ~10 calls in under 15 seconds. | **Excellent**. |

## 🔮 Future Improvements (With More Time)

* **Async Processing:** Currently, calls are processed sequentially (`for` loop). Using `asyncio` would allow processing 100+ calls in parallel, significantly reducing runtime.
* **Prompt Versioning:** Move prompts to a separate YAML file or use a tool like LangSmith to track prompt versions and performance over time.
* **Confidence Scoring:** The current `confidence` score is hallucinated by the LLM. I would replace this with a calculated score based on token probabilities (logprobs) if the API supported it.
* **Dockerization:** Containerize the application to ensure it runs consistently on any machine.

## 📂 Repository Structure

```text
.
├── src/
│   ├── main.py          # Entry point (CLI)
│   ├── llm_client.py    # Interface for Groq/OpenAI
│   └── schema.py        # Pydantic data models
├── data/
│   └── sample_calls.json # Input dataset
├── outputs/             # Generated JSON files (10 files)
├── logs/
│   └── pipeline.log     # Execution logs
├── requirements.txt     # Python dependencies
└── README.md            # Documentation
