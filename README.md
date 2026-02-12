# VibeCode Financial Analyst

A Python application that fetches the latest SEC filings (10-K and 10-Q) for publicly traded companies and analyzes them using Azure OpenAI (GPT-5).

## Features

-   **Fetch Filings**: Automatically downloads the latest Annual (10-K) and Quarterly (10-Q) reports from SEC EDGAR.
-   **AI Analysis**: Uses Azure OpenAI to summarize key financial results, risks, and outlook.
-   **User Interface**: Clean web interface built with Streamlit.
-   **CLI Support**: Can also be run from the command line.

## Setup

1.  **Install Dependencies**:
    ```bash
    cd vibecode
    poetry install
    ```

2.  **Environment Variables**:
    Ensure your `.env` file in `vibecode/.env` has the correct credentials:
    ```ini
    AZURE_URL="https://your-resource-name.openai.azure.com/"
    AZURE_API_KEY="your-api-key"
    ```

## Usage

### Run the Web Interface (Streamlit)
```bash
poetry run streamlit run src/vibecode/app.py
```

### Run the CLI
```bash
poetry run python src/vibecode/main.py TICKER
# Example:
poetry run python src/vibecode/main.py AAPL
```

## Configuration

-   The application defaults to looking for an Azure OpenAI deployment named `gpt-5`.
-   You can modify `src/vibecode/main.py` to change the `DEPLOYMENT_NAME` or adjust model parameters.
