"""
📥 Import de Données
Import Excel/CSV et génération de templates
"""
import streamlit as st

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from components.auth import require_admin, show_auth_status
from components.import_handler import show_import_interface

st.set_page_config(page_title="Import Données", page_icon="📥", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

# Interface d'import
show_import_interface()
