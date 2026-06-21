"""
modulos/ventas.py  –  CRUD de ventas con lógica transaccional.
Registrar una venta descuenta el stock; anularla lo repone.
"""

import streamlit as st
import pymysql
from config.database import ejecutar_query, obtener_conexion


def _cargar_ventas() -> list:
    return ejecutar_query("""
        SELECT
            v.id               AS 'ID',
            c.nombre           AS 'Cliente',
            p.nombre           AS 'Producto',
            v.cantidad         AS 'Cantidad',
            v.precio_unitario  AS 'Precio Unit.',
            v.total            AS 'Total',
            v.fecha            AS 'Fecha'
        FROM ventas v
        JOIN clientes  c ON v.cliente_id  = c.id
        JOIN productos p ON v.producto_id = p.id
        ORDER BY v.fecha DESC
    """) or []


def _cargar_clientes() -> list:
    return ejecutar_query("SELECT id, nombre FROM clientes ORDER BY nombre") or []


def _cargar_productos() -> list:
    return ejecutar_query("SELECT id, nombre, precio, stock FROM productos ORDER BY nombre") or []


def mostrar_seccion() -> None:
    st.title("📊 Gestión de Ventas")
    ventas    = _cargar_ventas()
    clientes  = _cargar_clientes()
    productos = _cargar_productos()

    # ── Métricas ──────────────────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Transacciones", len(ventas))
    ingresos = sum(float(v.get("Total", 0) or 0) for v in ventas)
    c2.metric("Ingresos Totales",    f"${ingresos:,.2f}")
    uds = sum(int(v.get("Cantidad", 0) or 0) for v in ventas)
    c3.metric("Unidades Vendidas",   uds)
    st.divider()

    t1, t2, t3 = st.tabs(["📋 Historial", "🛒 Registrar Venta", "🗑️ Anular Venta"])

    # HISTORIAL
    with t1:
        if ventas:
            st.dataframe(ventas, use_container_width=True, hide_index=True,
                column_config={
                    "ID":           st.column_config.NumberColumn("ID"),
                    "Cliente":      st.column_config.TextColumn("Cliente"),
                    "Producto":     st.column_config.TextColumn("Producto"),
                    "Cantidad":     st.column_config.NumberColumn("Cant."),
                    "Precio Unit.": st.column_config.NumberColumn("P. Unitario", format="$%.2f"),
                    "Total":        st.column_config.NumberColumn("Total",       format="$%.2f"),
                    "Fecha":        st.column_config.DatetimeColumn("Fecha",     format="DD/MM/YYYY HH:mm"),
                })
        else:
            st.info("ℹ️ No hay ventas registradas aún.")

    # REGISTRAR
    with t2:
        if not clientes:
            st.warning("⚠️ Primero registra al menos un cliente.")
        elif not productos:
            st.warning("⚠️ Primero registra al menos un producto.")
        else:
            st.subheader("Nueva Venta")
            d_cli  = {c["nombre"]: c["id"] for c in clientes}
            d_prod = {p["nombre"]: p        for p in productos}

            with st.form("f_add_venta", clear_on_submit=True):
                cli_sel  = st.selectbox("Cliente *",  list(d_cli.keys()))
                prod_sel = st.selectbox("Producto *", list(d_prod.keys()))
                prod_inf = d_prod[prod_sel]
                stock_d  = int(prod_inf["stock"])
                precio_u = float(prod_inf["precio"])

                st.info(f"💰 Precio: **${precio_u:.2f}** | 📦 Stock disponible: **{stock_d} uds.**")
                cantidad = st.number_input("Cantidad *", min_value=1, max_value=max(stock_d, 1), step=1, value=1)
                st.metric("Total estimado", f"${cantidad * precio_u:.2f}")
                ok = st.form_submit_button("💾 Procesar Venta", use_container_width=True, type="primary")

            if ok:
                if cantidad > stock_d:
                    st.error(f"❌ Stock insuficiente. Solo hay {stock_d} unidades.")
                else:
                    con = obtener_conexion()
                    if con:
                        try:
                            with con.cursor() as cur:
                                cur.execute(
                                    "INSERT INTO ventas (cliente_id,producto_id,cantidad,precio_unitario) VALUES (%s,%s,%s,%s)",
                                    (d_cli[cli_sel], prod_inf["id"], cantidad, precio_u),
                                )
                                cur.execute(
                                    "UPDATE productos SET stock = stock - %s WHERE id=%s",
                                    (cantidad, prod_inf["id"]),
                                )
                            st.success(f"✅ Venta registrada. Total: **${cantidad*precio_u:.2f}**")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ Error en la transacción: {e}")
                        finally:
                            con.close()

    # ANULAR
    with t3:
        if not ventas:
            st.info("ℹ️ No hay ventas para anular.")
        else:
            st.subheader("Anular Venta")
            st.warning("Al anular, la cantidad se devuelve al stock automáticamente.", icon="⚠️")

            ventas_raw = ejecutar_query("""
                SELECT v.id, v.cantidad, v.producto_id,
                       c.nombre AS cliente, p.nombre AS producto
                FROM ventas v
                JOIN clientes  c ON v.cliente_id  = c.id
                JOIN productos p ON v.producto_id = p.id
                ORDER BY v.fecha DESC
            """) or []

            if ventas_raw:
                ops = {f"[#{v['id']}] {v['cliente']} → {v['producto']} (x{v['cantidad']})": v
                       for v in ventas_raw}
                sel = ops[st.selectbox("Selecciona la venta", list(ops.keys()))]

                if st.button("🗑️ Confirmar Anulación", type="primary", use_container_width=True):
                    con = obtener_conexion()
                    if con:
                        try:
                            with con.cursor() as cur:
                                cur.execute("DELETE FROM ventas WHERE id=%s", (sel["id"],))
                                cur.execute(
                                    "UPDATE productos SET stock = stock + %s WHERE id=%s",
                                    (sel["cantidad"], sel["producto_id"]),
                                )
                            st.success("✅ Venta anulada y stock repuesto.")
                            st.rerun()
                        except pymysql.MySQLError as e:
                            st.error(f"❌ {e}")
                        finally:
                            con.close()
