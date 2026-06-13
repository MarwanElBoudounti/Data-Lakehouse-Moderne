import os
import importlib


def test_required_files_exist():
    base = os.path.dirname(os.path.dirname(__file__))
    paths = [
        os.path.join(base, 'data', 'gold', 'fact_orders.csv'),
        os.path.join(base, 'model.pkl'),
        os.path.join(base, 'app_streamlit.py')
    ]
    for p in paths:
        assert os.path.exists(p), f"Required file missing: {p}"


def test_core_imports():
    # Ensure core libraries can be imported (smoke test)
    try:
        import pandas as pd
        import sklearn
        import streamlit as st
    except Exception as e:
        raise AssertionError(f"Core import failed: {e}")
