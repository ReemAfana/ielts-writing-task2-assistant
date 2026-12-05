# IELTS Writing Task 2 Assistant

Many Arabic-speaking students preparing independently for the IELTS exam struggle to improve their Writing Task 2 essays without a private tutor due to a lack of realistic prompts, structural guidance, and clear feedback in Arabic. Designed for native Arabic-speaking IELTS candidates, this project provides tailored practice questions based on essay type and topic hints, analyzes essay structure and word count, and corrects writing mistakes with brief Arabic explanations. It is built using a FastAPI backend, Groq API, and a Streamlit interface, with API key authentication, rate limiting, and request logging for security and reliability.

## Key Features

- **Tailored Essay Prompt Generation (`/suggest-question`):** Generates realistic IELTS Academic Writing Task 2 questions based on a chosen essay type (_Opinion_, _Discussion_, _Problem-Solution_, _Advantages-Disadvantages_, _Two-Part Question_, or _Auto_) and optional topic hints.

- **Grammar & Spelling Correction (`/correct`):** Identifies sentence-level grammatical, lexical, and spelling mistakes, provides a clean corrected version of the essay, and explains each error concisely in Arabic.

- **Essay Structure & Task Analysis (`/analyze`):** Evaluates Task Response and Coherence & Cohesion, detects paragraph structure and word count metrics (checking against the 250-word IELTS threshold), highlights strengths and areas for improvement in Arabic, and offers an actionable top tip.

- **RTL-Ready Bilingual Interface:** Built with Streamlit supporting Right-to-Left (RTL) Arabic feedback alongside Left-to-Right (LTR) English essays.

- **Security & Reliability:** Includes API key header authentication (`X-API-Key`), sliding-window rate limiting per IP, structured schema validation (`strict: true` JSON schemas), and automatic retry mechanisms (`with_retry`).

## Technologies Used

- **Backend Framework:** Python, FastAPI, Uvicorn

- **Data Validation & Settings:** Pydantic, Pydantic Settings

- **AI Integration:** Groq API

- **Frontend Interface:** Streamlit

- **Reliability & Security:** Custom Sliding-Window Rate Limiter, API Key Authentication, Request Logging

## Project Structure

```
ielts-writing-assistant/
├── app/
│   ├── __init__.py
│   ├── config.py          # Environment variables and application settings
│   ├── schemas.py         # Pydantic request/response models and strict JSON schemas
│   ├── services.py        # Groq API integration, text metrics, validation, and retry logic
│   └── main.py            # FastAPI endpoints, authentication, rate limiting, and logging
├── streamlit_app.py       # Bilingual (Arabic/English) interactive frontend UI
├── requirements.txt       # Project dependencies
├── .env.example           # Example environment configuration
└── README.md              # Project documentation

```

## Installation Instructions

1. **Clone the repository:**

   ```
   git clone https://github.com/ReemAfana/ielts-writing-task2-assistant.git
   cd ielts-writing-assistant

   ```

2. **Create and activate a virtual environment:**

   ```
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate

   ```

3. **Install required dependencies:**

   ```
   pip install -r requirements.txt

   ```

4. **Configure environment variables:**
   Create a `.env` file in the root directory and add your configuration:

   ```
   GROQ_API_KEY=your_groq_api_key_here
   APP_API_KEY=your_internal_api_key_here
   MODEL_NAME=qwen/qwen3.8-27b
   MAX_TOKENS=2000

   ```

## Usage Instructions

1. **Start the FastAPI backend server:**

   ```
   uvicorn app.main:app --reload --port 8000

   ```

   You can verify that the server is running by visiting `http://127.0.0.1:8000/docs` or `http://127.0.0.1:8000/health`.

2. **Start the Streamlit frontend (in a separate terminal):**

   ```
   streamlit run streamlit_app.py

   ```

3. **Interact with the application:**
   - Open the local Streamlit URL (typically `http://localhost:8501`) in your browser.

   - Generate a practice prompt, write or paste your IELTS Task 2 essay, and run **Correction** or **Structure Analysis** to receive instant feedback in Arabic.

## Future Improvements

- **Official IELTS Band Score Estimation:** Add detailed scoring across all four official IELTS Writing descriptors (Task Response, Coherence & Cohesion, Lexical Resource, and Grammatical Range & Accuracy).

- **Progress Tracking & History:** Integrate a database (such as PostgreSQL or SQLite) with user accounts so students can save essays and track their improvement over time.

- **Model Answer Generator:** Provide high-scoring Band 8+ sample essays tailored to the generated prompt for comparison.

- **Cloud Deployment:** Deploy the FastAPI backend and Streamlit frontend to a cloud platform for public web access.

## Acknowledgments

Developed as a final project for the **Women in Tech Program** by **Paper Airplanes**.
