"""Streamlit page configuration and dashboard entry point."""

import streamlit as st


def main() -> None:
    st.set_page_config(page_title="MarketLens")
    st.title("MarketLens")
    st.info("Forecast unavailable. Market data and forecast jobs are pending.")
