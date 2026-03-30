"""
Sidebar component: system info, model info, and controls.
"""

import streamlit as st


def render_sidebar():
    """Render the sidebar with system info and controls."""
    with st.sidebar:
        st.markdown("## ⚙️ Configuración")

        # Device info
        st.subheader("Información del Sistema")
        device_info = st.session_state.device_info
        st.info(f"""
        **Device:** {device_info['device'].upper()}
        **CUDA Available:** {device_info['cuda_available']}
        """)

        if device_info['cuda_available'] == 'True':
            st.success(f"GPU disponible: {device_info.get('cuda_device', 'N/A')}")
            st.caption(f"Memoria: {device_info.get('cuda_memory', 'N/A')}")

        st.divider()

        # Clear chat history
        if st.button("🗑️ Limpiar historial"):
            st.session_state.messages = []
            st.success("Historial limpiado")

        st.divider()

        # Model info
        st.subheader("Modelos Utilizados")
        st.markdown("""
        - **Traducción:** MarianMT (Helsinki-NLP/opus-mt)
        - **Texto a Audio:** MMS-TTS (Facebook)
        - **OCR:** Tesseract (Optional)
        """)

        st.divider()

        st.markdown("""
        <small>
        Powered by 🤗 Transformers, PyTorch, y Streamlit
        </small>
        """, unsafe_allow_html=True)
