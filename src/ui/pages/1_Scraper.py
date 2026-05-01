"""Streamlit page for scraping job descriptions from URLs."""

import sys
from pathlib import Path

import streamlit as st

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.scraper import fetch_and_parse, save_job_to_yaml


def main():
    st.set_page_config(page_title="Job Scraper", layout="wide")

    st.title("🔍 Job Description Scraper")
    st.markdown(
        "Scrape job descriptions from URLs or paste them manually to save to the database"
    )

    # Create tabs for different input methods
    tab1, tab2 = st.tabs(["🌐 Scrape from URL", "📝 Copy & Paste"])

    # Tab 1: URL Scraping
    with tab1:
        st.subheader("📋 Scraper Input")
        col1, col2 = st.columns([4, 1])

        with col1:
            url = st.text_input(
                "Job Posting URL",
                placeholder="https://example.com/job-posting",
                help="Enter the full URL of the job posting page",
            )

        with col2:
            scrape_button = st.button(
                "🚀 Scrape", use_container_width=True, type="primary"
            )

        # Scraping logic
        if scrape_button:
            if not url:
                st.error("❌ Please enter a URL")
            else:
                with st.spinner("Scraping..."):
                    description = fetch_and_parse(url)

                if not description:
                    st.error(
                        "❌ Failed to scrape URL. Please check the URL and try again."
                    )
                else:
                    # Display scraped content
                    st.subheader("✅ Scraped Content")
                    st.text_area(
                        "Job Description",
                        description,
                        height=300,
                        disabled=True,
                        label_visibility="collapsed",
                    )

                    # Save to YAML
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("💾 Save to Database", use_container_width=True):
                            success, file_path, error = save_job_to_yaml(
                                url, description
                            )
                            if success:
                                st.success(f"✅ Job successfully saved to {file_path}!")
                            else:
                                st.error(f"❌ Failed to save job data: {error}")

                    with col2:
                        st.button(
                            "🔄 Scrape Another",
                            use_container_width=True,
                            on_click=lambda: st.rerun(),
                        )

    # Tab 2: Copy & Paste
    with tab2:
        st.subheader("📋 Manual Entry")
        st.markdown("Paste job description and optionally provide a URL reference")

        with st.form(key="paste_form"):
            # Input fields
            paste_url = st.text_input(
                "Job Posting URL (Optional)",
                placeholder="https://example.com/job-posting",
                help="Optional: URL reference for this job posting",
            )

            pasted_description = st.text_area(
                "Job Description",
                placeholder="Paste the job description here...",
                height=300,
                help="Paste the complete job description text",
            )

            # Save button
            submitted = st.form_submit_button(
                "💾 Save to Database", use_container_width=True, type="primary"
            )

            if submitted:
                if not pasted_description.strip():
                    st.error("❌ Please paste a job description")
                else:
                    # Use a default URL if none provided
                    final_url = (
                        paste_url if paste_url.strip() else "https://manual-entry.local"
                    )

                    success, file_path, error = save_job_to_yaml(
                        final_url, pasted_description
                    )
                    if success:
                        st.success(f"✅ Job successfully saved to {file_path}!")
                    else:
                        st.error(f"❌ Failed to save job data: {error}")


if __name__ == "__main__":
    main()
