"""
menu.py  –  Barra de navegación lateral.
"""

import streamlit as st

PAGINAS = ["Clientes", "Productos", "Ventas"]
ICONOS  = {"Clientes": "👥", "Productos": "📦", "Ventas": "📊"}


def mostrar_menu() -> None:
    with st.sidebar:
        usuario = st.session_state.get("usuario_actual", "Usuario")
        st.markdown(f"## 👤 {usuario}")
        st.caption("Sistema de Gestión Empresarial")
        st.divider()

        st.markdown("**📁 Módulos**")
        for pag in PAGINAS:
            activo = st.session_state.get("pagina_actual") == pag
            if st.button(
                f"{ICONOS[pag]}  {pag}",
                key=f"nav_{pag}",
                use_container_width=True,
                type="primary" if activo else "secondary",
            ):
                st.session_state["pagina_actual"] = pag
                st.rerun()

        st.divider()
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            for k in ["autenticado", "usuario_actual", "usuario_id", "pagina_actual"]:
                st.session_state.pop(k, None)
            st.rerun()
