"""
modulos/clientes.py  –  CRUD completo de clientes.
"""

import streamlit as st
import pymysql
from config.database import ejecutar_query, obtener_conexion


def _cargar() -> list:
    return ejecutar_query("SELECT * FROM clientes ORDER BY id DESC") or []


def _tiene_ventas(cid: int) -> bool:
    r = ejecutar_query("SELECT COUNT(*) AS n FROM ventas WHERE cliente_id=%s", (cid,), fetch="one")
    return bool(r and r["n"] > 0)


def mostrar_seccion() -> None:
    st.title("👥 Gestión de Clientes")
    datos = _cargar()

    # ── Métricas ──────────────────────────────────────────────────────────────
    c1, c2 = st.columns(2)
    c1.metric("Total de Clientes",    len(datos))
    c2.metric("Con Email registrado", sum(1 for c in datos if c.get("email")))
    st.divider()

    # ── Tabs ──────────────────────────────────────────────────────────────────
    t1, t2, t3, t4 = st.tabs(["📋 Ver", "➕ Agregar", "✏️ Editar", "🗑️ Eliminar"])

    # VER
    with t1:
        if datos:
            st.dataframe(datos, use_container_width=True, hide_index=True,
                column_config={
                    "id":        st.column_config.NumberColumn("ID"),
                    "nombre":    st.column_config.TextColumn("Nombre"),
                    "email":     st.column_config.TextColumn("Email"),
                    "telefono":  st.column_config.TextColumn("Teléfono"),
                    "creado_en": st.column_config.DatetimeColumn("Registrado", format="DD/MM/YYYY HH:mm"),
                })
        else:
            st.info("ℹ️ No hay clientes registrados.")

    # AGREGAR
    with t2:
        st.subheader("Nuevo Cliente")
        with st.form("f_add_cli", clear_on_submit=True):
            nombre   = st.text_input("Nombre *",   max_chars=100, placeholder="Ej. María García")
            email    = st.text_input("Email",       max_chars=100, placeholder="maria@correo.com")
            telefono = st.text_input("Teléfono",    max_chars=20,  placeholder="+503 7000-0000")
            ok = st.form_submit_button("💾 Guardar", use_container_width=True, type="primary")
        if ok:
            if not nombre.strip():
                st.warning("⚠️ El nombre es obligatorio.")
            else:
                con = obtener_conexion()
                if con:
                    try:
                        with con.cursor() as cur:
                            cur.execute(
                                "INSERT INTO clientes (nombre,email,telefono) VALUES (%s,%s,%s)",
                                (nombre.strip(), email.strip() or None, telefono.strip() or None),
                            )
                        st.success("✅ Cliente guardado.")
                        st.rerun()
                    except pymysql.MySQLError as e:
                        st.error("❌ Ya existe un cliente con ese email." if "Duplicate" in str(e) else f"❌ {e}")
                    finally:
                        con.close()

    # EDITAR
    with t3:
        if not datos:
            st.info("ℹ️ Sin clientes disponibles.")
        else:
            st.subheader("Editar Cliente")
            ops = {f"[{c['id']}] {c['nombre']}": c for c in datos}
            sel = ops[st.selectbox("Selecciona", list(ops.keys()), key="sel_edit_cli")]
            with st.form("f_edit_cli"):
                nn = st.text_input("Nombre",   value=sel["nombre"],          max_chars=100)
                ne = st.text_input("Email",    value=sel["email"] or "",      max_chars=100)
                nt = st.text_input("Teléfono", value=sel["telefono"] or "",   max_chars=20)
                ok2 = st.form_submit_button("💾 Actualizar", use_container_width=True, type="primary")
            if ok2:
                if not nn.strip():
                    st.warning("⚠️ El nombre no puede estar vacío.")
                else:
                    con = obtener_conexion()
                    if con:
                        try:
                            with con.cursor() as cur:
                                cur.execute(
                                    "UPDATE clientes SET nombre=%s,email=%s,telefono=%s WHERE id=%s",
                                    (nn.strip(), ne.strip() or None, nt.strip() or None, sel["id"]),
                                )
                            st.success("✅ Cliente actualizado.")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ {e}")
                        finally:
                            con.close()

    # ELIMINAR
    with t4:
        if not datos:
            st.info("ℹ️ Sin clientes disponibles.")
        else:
            st.subheader("Eliminar Cliente")
            st.warning("Los clientes con ventas asociadas no pueden eliminarse.", icon="⚠️")
            ops2 = {f"[{c['id']}] {c['nombre']}": c["id"] for c in datos}
            cid  = ops2[st.selectbox("Selecciona", list(ops2.keys()), key="sel_del_cli")]
            if st.button("🗑️ Eliminar", type="primary", use_container_width=True):
                if _tiene_ventas(cid):
                    st.error("❌ No se puede eliminar: tiene ventas asociadas.")
                else:
                    con = obtener_conexion()
                    if con:
                        try:
                            with con.cursor() as cur:
                                cur.execute("DELETE FROM clientes WHERE id=%s", (cid,))
                            st.success("✅ Cliente eliminado.")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ {e}")
                        finally:
                            con.close()
