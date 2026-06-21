"""
modulos/productos.py  –  CRUD completo de productos e inventario.
"""

import streamlit as st
import pymysql
from config.database import ejecutar_query, obtener_conexion


def _cargar() -> list:
    return ejecutar_query("SELECT * FROM productos ORDER BY id DESC") or []


def _tiene_ventas(pid: int) -> bool:
    r = ejecutar_query("SELECT COUNT(*) AS n FROM ventas WHERE producto_id=%s", (pid,), fetch="one")
    return bool(r and r["n"] > 0)


def mostrar_seccion() -> None:
    st.title("📦 Gestión de Productos")
    datos = _cargar()

    # ── Métricas ──────────────────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Productos",   len(datos))
    c2.metric("Unidades en Stock", sum(p.get("stock", 0) for p in datos))
    c3.metric("Sin Stock",         sum(1 for p in datos if p.get("stock", 0) == 0))
    st.divider()

    t1, t2, t3, t4 = st.tabs(["📋 Ver", "➕ Agregar", "✏️ Editar", "🗑️ Eliminar"])

    # VER
    with t1:
        if datos:
            bajo = [p["nombre"] for p in datos if 0 < p.get("stock", 0) <= 5]
            if bajo:
                st.warning(f"⚠️ Bajo stock: {', '.join(bajo)}")
            st.dataframe(datos, use_container_width=True, hide_index=True,
                column_config={
                    "id":        st.column_config.NumberColumn("ID"),
                    "nombre":    st.column_config.TextColumn("Producto"),
                    "precio":    st.column_config.NumberColumn("Precio",  format="$%.2f"),
                    "stock":     st.column_config.NumberColumn("Stock"),
                    "creado_en": st.column_config.DatetimeColumn("Registrado", format="DD/MM/YYYY"),
                })
        else:
            st.info("ℹ️ No hay productos en el inventario.")

    # AGREGAR
    with t2:
        st.subheader("Nuevo Producto")
        with st.form("f_add_prod", clear_on_submit=True):
            nombre = st.text_input("Nombre *", max_chars=100, placeholder="Ej. Laptop Dell XPS")
            cp, cs = st.columns(2)
            precio = cp.number_input("Precio ($) *", min_value=0.00, step=0.01, format="%.2f")
            stock  = cs.number_input("Stock *",      min_value=0,    step=1)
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
                                "INSERT INTO productos (nombre,precio,stock) VALUES (%s,%s,%s)",
                                (nombre.strip(), precio, stock),
                            )
                        st.success("✅ Producto guardado.")
                        st.rerun()
                    except pymysql.MySQLError as e:
                        st.error(f"❌ {e}")
                    finally:
                        con.close()

    # EDITAR
    with t3:
        if not datos:
            st.info("ℹ️ Sin productos disponibles.")
        else:
            st.subheader("Editar Producto")
            ops = {f"[{p['id']}] {p['nombre']}": p for p in datos}
            sel = ops[st.selectbox("Selecciona", list(ops.keys()), key="sel_edit_prod")]
            with st.form("f_edit_prod"):
                nn = st.text_input("Nombre", value=sel["nombre"], max_chars=100)
                cp2, cs2 = st.columns(2)
                np_ = cp2.number_input("Precio ($)", value=float(sel["precio"]), min_value=0.00, step=0.01, format="%.2f")
                ns  = cs2.number_input("Stock",      value=int(sel["stock"]),    min_value=0,    step=1)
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
                                    "UPDATE productos SET nombre=%s,precio=%s,stock=%s WHERE id=%s",
                                    (nn.strip(), np_, ns, sel["id"]),
                                )
                            st.success("✅ Producto actualizado.")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ {e}")
                        finally:
                            con.close()

    # ELIMINAR
    with t4:
        if not datos:
            st.info("ℹ️ Sin productos disponibles.")
        else:
            st.subheader("Eliminar Producto")
            st.warning("Los productos con ventas asociadas no pueden eliminarse.", icon="⚠️")
            ops2 = {f"[{p['id']}] {p['nombre']}": p["id"] for p in datos}
            pid  = ops2[st.selectbox("Selecciona", list(ops2.keys()), key="sel_del_prod")]
            if st.button("🗑️ Eliminar", type="primary", use_container_width=True):
                if _tiene_ventas(pid):
                    st.error("❌ No se puede eliminar: tiene ventas asociadas.")
                else:
                    con = obtener_conexion()
                    if con:
                        try:
                            with con.cursor() as cur:
                                cur.execute("DELETE FROM productos WHERE id=%s", (pid,))
                            st.success("✅ Producto eliminado.")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ {e}")
                        finally:
                            con.close()
