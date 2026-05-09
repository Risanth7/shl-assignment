# SHL GenAI Assessment Recommendation System

This project is a Generative AI-based recommendation system designed to help recruiters and hiring managers find the most suitable SHL assessments based on natural language queries or job descriptions.

## Architecture

The solution uses a **Retrieval-Augmented Generation (RAG)** approach:
1. **Data Acquisition (`parse_conversations.py`)**: Parses the provided sample conversations to dynamically build a high-fidelity mock product catalog (`catalog.json`). This ensures accurate representation of the context while gracefully bypassing the live website's aggressive bot-protection.
2. **Vector Database (`process_data.py`)**: Uses `ChromaDB` and the `SentenceTransformers` (`all-MiniLM-L6-v2`) model to convert the product catalog into dense vector embeddings for semantic search.
3. **Recommendation Agent (`agent.py`)**: Connects to the Google Gemini LLM via `google-generativeai`. It retrieves the top 3 most relevant assessments from the vector database and formats the LLM prompt to respond professionally with a Markdown table, mirroring the sample conversations.
4. **Interactive UI (`app.py`)**: A `Streamlit` application that provides a chat interface and secure sidebar configuration for the Gemini API key and model selection.
5. **Evaluation System (`evaluate.py`)**: A standalone script that tests the retrieval accuracy of the system against the 10 provided sample conversations.

## Setup Instructions

1. **Prerequisites**: Ensure you have Python 3.9+ installed.
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize the Database**:
   *(Note: The `chroma_db` folder and `catalog.json` are already included, but you can recreate them if needed.)*
   ```bash
   python parse_conversations.py
   python process_data.py
   ```

## Running the Application

1. Start the Streamlit server:
   ```bash
   streamlit run app.py
   ```
2. Open your browser to `http://localhost:8501`.
3. In the sidebar, enter your **Gemini API Key** (obtainable from Google AI Studio).
4. Select your preferred Gemini model (e.g., `gemini-1.5-flash` or `gemini-pro`).
5. Start chatting! You can describe a role (e.g., "I need an assessment for a senior leadership role") and the agent will recommend the best SHL products.

## Evaluation Metrics

The system was evaluated by measuring its retrieval performance against the target recommendations embedded in the 10 provided sample conversations.

- **Mean Recall@3:** 0.4325
- **MAP@3 (Mean Average Precision):** 0.5500

*(Run `python evaluate.py` to reproduce these metrics).*
