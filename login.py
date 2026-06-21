"""
login.py  –  Pantalla de autenticación de usuarios.
"""

import streamlit as st
from config.database import ejecutar_query


def mostrar_login() -> None:
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("### 🔑 Iniciar Sesión")
        st.caption("Ingresa tus credenciales para acceder al sistema.")
        st.divider()

        with st.form("form_login"):
            usuario   = st.text_input("👤 Usuario",    placeholder="admin", max_chars=50)
            contrasena = st.text_input("🔒 Contraseña", placeholder="••••••••", type="password", max_chars=255)
            ingresar  = st.form_submit_button("Ingresar →", use_container_width=True, type="primary")

        if ingresar:
            if not usuario or not contrasena:
                st.warning("⚠️ Completa todos los campos.")
                return

            fila = ejecutar_query(
                "SELECT id, usuario FROM usuarios WHERE usuario=%s AND contrasena=%s",
                (usuario, contrasena),
                fetch="one",
            )

            if fila:
                st.session_state.update({
                    "autenticado":    True,
                    "usuario_actual": fila["usuario"],
                    "usuario_id":     fila["id"],
                    "pagina_actual":  "Clientes",
                })
                st.success(f"✅ ¡Bienvenido, {fila['usuario']}!")
                st.rerun()
            else:
                st.error("❌ Usuario o contraseña incorrectos.")
