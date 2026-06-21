"""
app.py  –  Punto de entrada principal de la aplicación Streamlit.
"""

import streamlit as st
from login import mostrar_login
from menu  import mostrar_menu
from modulos import clientes, productos, ventas

st.set_page_config(
    page_title = "Sistema de Gestión",
    page_icon  = "🖥️",
    layout     = "wide",
    initial_sidebar_state = "expanded",
)

st.markdown("""
<style>
    .main > div { padding-top: 1.5rem; }
    [data-testid="stSidebarContent"] { padding-top: 1rem; }
    div[data-testid="metric-container"] {
        background: #f0f2f6; border-radius: 8px; padding: 12px;
    }
</style>
""", unsafe_allow_html=True)

# Inicializar estado
if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

# Enrutamiento
if not st.session_state["autenticado"]:
    st.title("🖥️ Sistema de Gestión Empresarial")
    st.caption("Clever Cloud · MySQL · Streamlit")
    st.divider()
    mostrar_login()
else:
    mostrar_menu()
    pagina = st.session_state.get("pagina_actual", "Clientes")
    if   pagina == "Clientes":  clientes.mostrar_seccion()
    elif pagina == "Productos": productos.mostrar_seccion()
    elif pagina == "Ventas":    ventas.mostrar_seccion()
