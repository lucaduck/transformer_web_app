"""
Transformer Web App - Chat Interface
Summarization, Translation, and Image-based Text Processing

Features:
- Upload images and extract text (OCR)
- Summarize English/Spanish text (T5-Base)
- Translate English <-> Spanish (MarianMT)
- Fast inference with model caching
- Chat-like interface with Streamlit
"""

import streamlit as st
import logging

from components.common import inject_custom_css, initialize_session_state
from components.sidebar import render_sidebar
from components.chat_tab import render_chat_tab
from components.image_tab import render_image_tab
from components.summary_tab import render_tts_tab
from components.translation_tab import render_translation_tab

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Streamlit page config
st.set_page_config(
    page_title="🤖 Transformer Web App",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    """Main app — orchestrates components."""
    inject_custom_css()
    initialize_session_state()

    # Header
    st.markdown("""
        <h1 class="main-header">🤖 Transformer Web App</h1>
        <p><strong>Traducción, Resumen e Imagen</strong></p>
        <hr>
    """, unsafe_allow_html=True)

    # Sidebar
    render_sidebar()

    # Main content — Tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["💬 Chat", "🖼️ Imagen", "🔊 Texto a Audio", "🌐 Traducción"]
    )

    with tab1:
        render_chat_tab()

    with tab2:
        render_image_tab()

    with tab3:
        render_tts_tab()

    with tab4:
        render_translation_tab()


if __name__ == "__main__":
    main()
