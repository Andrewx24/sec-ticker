import os
import sys
import glob
from pathlib import Path
import click
from dotenv import load_dotenv
from sec_edgar_downloader import Downloader
from bs4 import BeautifulSoup
from openai import AzureOpenAI

# Load environment variables
load_dotenv()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_URL")
AZURE_OPENAI_KEY = os.getenv("AZURE_API_KEY")
AZURE_OPENAI_API_VERSION = "2024-02-15-preview"  # Using a recent preview version
DEPLOYMENT_NAME = "gpt-5"

def get_latest_filing_content(ticker, filing_type, download_dir):
    """
    Downloads the latest filing of a specific type and returns its text content.
    """
    dl = Downloader("VibeCode", "andyaliaj@gmail.com", download_dir)
    
    click.echo(f"Downloading latest {filing_type} for {ticker}...")
    try:
        # Download the latest filing
        dl.get(filing_type, ticker, limit=1)
    except Exception as e:
        click.echo(f"Error downloading {filing_type}: {e}", err=True)
        return None

    # Construct the path to the downloaded file
    # sec-edgar-downloader saves to: <download_dir>/sec-edgar-filings/<ticker>/<filing_type>/<accession_number>/full-submission.txt
    # However, newer versions might save the primary document as HTML.
    # Let's search for the file.
    search_path = os.path.join(download_dir, "sec-edgar-filings", ticker, filing_type, "*", "*.txt")
    files = glob.glob(search_path)
    
    if not files:
        # Try searching for .html if .txt not found (some versions save as html)
        search_path = os.path.join(download_dir, "sec-edgar-filings", ticker, filing_type, "*", "*.html")
        files = glob.glob(search_path)

    if not files:
        click.echo(f"No {filing_type} found for {ticker} after download attempt.", err=True)
        return None

    # Use the first match (should be the latest since we limited to 1)
    file_path = files[0]
    
    click.echo(f"Parsing {filing_type} from {file_path}...")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Parse HTML to extract text
        soup = BeautifulSoup(content, "lxml")
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
            
        text = soup.get_text(separator="\n")
        
        # Clean up text (simple whitespace normalization)
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        click.echo(f"Error parsing {filing_type}: {e}", err=True)
        return None

def analyze_with_gpt5(text, ticker, filing_type):
    """
    Sends the text to Azure OpenAI for analysis.
    """
    if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_KEY:
        click.echo("Error: AZURE_URL and AZURE_API_KEY must be set in .env", err=True)
        return

    client = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        api_version=AZURE_OPENAI_API_VERSION
    )

    # Truncate text if it's too long, though GPT-5 likely has a huge context.
    # Let's play it safe with a reasonable large limit or just send it all if we assume large context.
    # For now, let's take the first 50,000 characters to be safe for a demo and faster response.
    truncated_text = text[:50000]
    if len(text) > 50000:
        click.echo(f"Warning: {filing_type} text truncated to first 50,000 chars for analysis.")

    prompt = (
        f"You are a financial analyst. Analyze the following {filing_type} filing for {ticker}. "
        "Summarize the key financial results, risks, and future outlook. "
        "Highlight any significant changes or concerns.\n\n"
        f"--- FILING TEXT START ---\n{truncated_text}\n--- FILING TEXT END ---"
    )

    click.echo(f"Sending request to Azure OpenAI model '{DEPLOYMENT_NAME}'...")
    
    try:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": "You are a helpful financial assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2500,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        click.echo(f"Error calling Azure OpenAI: {e}", err=True)
        return None

@click.command()
@click.argument('ticker')
def main(ticker):
    """
    Fetches the latest 10-K and 10-Q filings for TICKER and analyzes them using Azure OpenAI GPT-5.
    """
    ticker = ticker.upper()
    download_dir = "temp_sec_filings"
    
    # Analyze 10-Q (Quarterly)
    q_text = get_latest_filing_content(ticker, "10-Q", download_dir)
    if q_text:
        click.echo(f"\n--- Analysis for {ticker} 10-Q ---")
        analysis = analyze_with_gpt5(q_text, ticker, "10-Q")
        if analysis:
            click.echo(analysis)
            
    # Analyze 10-K (Annual)
    k_text = get_latest_filing_content(ticker, "10-K", download_dir)
    if k_text:
        click.echo(f"\n--- Analysis for {ticker} 10-K ---")
        analysis = analyze_with_gpt5(k_text, ticker, "10-K")
        if analysis:
            click.echo(analysis)

if __name__ == '__main__':
    main()
