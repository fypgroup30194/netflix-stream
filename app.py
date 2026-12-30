"""Entry point:  streamlit run app.py"""
import logging
import os

import streamlit as st

import auth
import database as db
import ui

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@st.cache_resource(show_spinner=False)
def setup():
    """Run once per server process: migrate, seed, create the admin."""
    try:
        for key, value in st.secrets.items():
            if isinstance(value, str):
                os.environ.setdefault(key, value)
    except FileNotFoundError:
        logging.info("No secrets configured")
    db.init()
    try:
        auth.bootstrap_admin()
    except auth.AuthError as error:
        logging.error("Admin account not created: %s", error)


try:
    setup()
    ui.main()
except Exception:
    logging.exception("Page failed")
    st.error("Something went wrong. Please reload the page.")
