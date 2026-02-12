import streamlit as st
import os
import sys

# Ensure we can import from vibecode package
# Adding the parent directory of 'vibecode' to sys.path if needed, 
# but since we are running via poetry/python -m, imports should work if structured correctly.
# However, to be safe when running `streamlit run src/vibecode/app.py`:
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(os.path.dirname(current_dir)) # vibecode root
sys.path.append(os.path.join(parent_dir, "src"))

from vibecode.main import get_latest_filing_content, analyze_with_gpt5

st.set_page_config(page_title="VibeCode Financial Analyst", layout="wide")

st.title("📊 VibeCode Financial Analyst")
st.markdown("Get the latest SEC filings and analyze them with Azure OpenAI (GPT-5).")

# Sidebar for inputs
with st.sidebar:
    st.header("Configuration")
    ticker = st.text_input("Enter Stock Ticker", value="AAPL", max_chars=10).upper()
    
    st.info(f"Targeting: **{ticker}**")

# Main content
col1, col2 = st.columns(2)

with col1:
    st.subheader("Quarterly (10-Q)")
    if st.button("Analyze Latest 10-Q"):
        with st.spinner(f"Fetching and analyzing 10-Q for {ticker}..."):
            download_dir = "temp_sec_filings"
            # Create download dir if not exists
            if not os.path.exists(download_dir):
                os.makedirs(download_dir)
                
            text = get_latest_filing_content(ticker, "10-Q", download_dir)
            if text:
                st.success("10-Q Downloaded & Parsed!")
                with st.expander("View Raw Text Snippet"):
                    st.text(text[:2000] + "...")
                
                analysis = analyze_with_gpt5(text, ticker, "10-Q")
                if analysis:
                    st.markdown("### GPT-5 Analysis")
                    st.write(analysis)
                else:
                    st.error("Failed to generate analysis.")
            else:
                st.error("Failed to download or parse 10-Q.")

with col2:
    st.subheader("Annual (10-K)")
    if st.button("Analyze Latest 10-K"):
        with st.spinner(f"Fetching and analyzing 10-K for {ticker}..."):
            download_dir = "temp_sec_filings"
            # Create download dir if not exists
            if not os.path.exists(download_dir):
                os.makedirs(download_dir)

            text = get_latest_filing_content(ticker, "10-K", download_dir)
            if text:
                st.success("10-K Downloaded & Parsed!")
                with st.expander("View Raw Text Snippet"):
                    st.text(text[:2000] + "...")
                
                analysis = analyze_with_gpt5(text, ticker, "10-K")
                if analysis:
                    st.markdown("### GPT-5 Analysis")
                    st.write(analysis)
                else:
                    st.error("Failed to generate analysis.")
            else:
                st.error("Failed to download or parse 10-K.")

st.markdown("---")
st.caption("Powered by Azure OpenAI and SEC Edgar Downloader")
