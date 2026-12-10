"""Placeholder page: proves the container reaches the API. T28 replaces it with the real form."""

import os

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.title("Ictus: stroke classification prototype")
st.warning(
    "Classification of a profile, not a proven future risk. Never enter real patient data.",
    icon="⚠️",
)

try:
    health = httpx.get(f"{API_URL}/health", timeout=3).json()
    st.success(f"API reachable (model loaded: {health['model_loaded']})")
except (httpx.HTTPError, ValueError):
    st.error("The API is not reachable right now. Please try again in a moment.")
