import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.db.queries import (
    get_most_wanted_skill,
    get_top_skills_by_category,
    get_total_jobs,
    get_unique_skills_count,
)


def init_db_connection():
    """Initialize database connection."""
    return sqlite3.connect("jobs.db")


def main():
    st.set_page_config(page_title="Job Skills Dashboard", layout="wide")

    # Title
    st.title("📊 Job Skills Market Dashboard")
    st.markdown("Explore in-demand skills across job market data")

    # Sidebar filters
    st.sidebar.header("🎛️ Filters")

    top_n = st.sidebar.slider(
        "Top N Skills to Display",
        min_value=5,
        max_value=30,
        value=10,
        step=1,
        help="Number of top skills to show in each chart",
    )

    # Optional: date range filter (commented for now, can be expanded)
    date_range = st.sidebar.selectbox(
        "Date Range",
        ["All Time", "Last 30 Days", "Last 90 Days"],
        help="Filter jobs by date range",
    )

    category_filter = st.sidebar.multiselect(
        "Filter by Category",
        ["hard_skills", "tools", "soft_skills"],
        default=["hard_skills", "tools", "soft_skills"],
        help="Select which skill categories to display",
    )

    # Connect to database
    conn = init_db_connection()

    # Row 1: Metric Cards
    st.markdown("---")
    col1, col2, col3 = st.columns(3)

    with col1:
        total_jobs_df = get_total_jobs(conn)
        total_jobs = total_jobs_df.iloc[0, 0]
        st.metric(label="📈 Total Jobs", value=total_jobs)

    with col2:
        unique_skills_df = get_unique_skills_count(conn)
        unique_skills = unique_skills_df.iloc[0, 0]
        st.metric(label="🎯 Unique Skills", value=unique_skills)

    with col3:
        most_wanted_df = get_most_wanted_skill(conn)
        most_wanted_skill = most_wanted_df.iloc[0, 0]
        most_wanted_count = most_wanted_df.iloc[0, 2]
        st.metric(
            label="⭐ Most Wanted Skill",
            value=most_wanted_skill,
            delta=f"{most_wanted_count} occurrences",
        )

    st.markdown("---")

    # Row 2: Top Hard Skills
    if "hard_skills" in category_filter:
        st.subheader("💻 Top Hard Skills")
        hard_skills_df = get_top_skills_by_category(conn, "hard_skills", top_n)

        if not hard_skills_df.empty:
            fig = px.bar(
                hard_skills_df,
                y="skill",
                x="count",
                orientation="h",
                labels={"skill": "Skill", "count": "Frequency"},
                height=400,
            )
            fig.update_layout(
                dragmode=False,
                xaxis=dict(fixedrange=True),
                yaxis=dict(fixedrange=True),
                hovermode="y unified",
            )
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hard skills data available")

    # Row 3: Top Tools
    if "tools" in category_filter:
        st.subheader("🔧 Top Tools")
        tools_df = get_top_skills_by_category(conn, "tools", top_n)

        if not tools_df.empty:
            fig = px.bar(
                tools_df,
                y="skill",
                x="count",
                orientation="h",
                labels={"skill": "Tool", "count": "Frequency"},
                height=400,
            )
            fig.update_layout(
                dragmode=False,
                xaxis=dict(fixedrange=True),
                yaxis=dict(fixedrange=True),
                hovermode="y unified",
            )
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No tools data available")

    # Row 4: Top Soft Skills
    if "soft_skills" in category_filter:
        st.subheader("🤝 Top Soft Skills")
        soft_skills_df = get_top_skills_by_category(conn, "soft_skills", top_n)

        if not soft_skills_df.empty:
            fig = px.bar(
                soft_skills_df,
                y="skill",
                x="count",
                orientation="h",
                labels={"skill": "Skill", "count": "Frequency"},
                height=400,
            )
            fig.update_layout(
                dragmode=False,
                xaxis=dict(fixedrange=True),
                yaxis=dict(fixedrange=True),
                hovermode="y unified",
            )
            fig.update_yaxes(categoryorder="total ascending")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No soft skills data available")

    # Footer with stats
    st.markdown("---")
    st.caption(
        f"Dashboard updated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Data from job descriptions"
    )

    conn.close()


if __name__ == "__main__":
    main()
