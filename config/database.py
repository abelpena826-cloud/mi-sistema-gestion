"""
config/database.py
Módulo de configuración y conexión a la base de datos MySQL en Clever Cloud.
"""

import pymysql
import streamlit as st

DB_CONFIG = {
    "host":           "be5bmntqvmjb45dbc68h-mysql.services.clever-cloud.com",
    "user":           "ufrsewvahgrdaghy",
    "password":       "UxDnJbPxibZaLwBC6Xt1",
    "database":       "be5bmntqvmjb45dbc68h",
    "port":           3306,
    "autocommit":     True,
    "connect_timeout": 10,
    "charset":        "utf8mb4",
}


def obtener_conexion():
    """Establece y retorna una conexión activa a MySQL."""
    try:
        return pymysql.connect(**DB_CONFIG)
    except pymysql.MySQLError as e:
        st.error(f"❌ No se pudo conectar a la base de datos: {e}")
        return None


def ejecutar_query(sql: str, params: tuple = (), fetch: str = "all"):
    """
    Ejecuta una sentencia SQL.
    fetch='all'  → lista de dicts
    fetch='one'  → un dict
    fetch='none' → solo ejecuta (INSERT/UPDATE/DELETE)
    Retorna False si hay error de BD.
    """
    conexion = obtener_conexion()
    if not conexion:
        return False
    try:
        with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, params)
            if fetch == "all":
                return cursor.fetchall()
            if fetch == "one":
                return cursor.fetchone()
            return True
    except pymysql.MySQLError as e:
        st.error(f"❌ Error SQL: {e}")
        return False
    finally:
        conexion.close()
