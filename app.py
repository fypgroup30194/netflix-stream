"""Entry point:  streamlit run app.py"""
import logging
import os

import streamlit as st
from streamlit import App

import auth
import database as db
from web import routes

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

# Make root-level Streamlit secrets (local file or Cloud dashboard) visible to the server routes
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

app = App("ui.py", routes=routes)
