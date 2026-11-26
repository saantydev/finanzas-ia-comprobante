import sqlite3
import json
import pandas as pd

DB_NAME = "comprobantes.db"

def inicializar_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comprobantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            comercio TEXT NOT NULL,
            fecha TEXT,
            items TEXT,
            monto_total REAL,
            categoria TEXT,
            fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def guardar_comprobante(datos: dict):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO comprobantes (comercio, fecha, items, monto_total, categoria)
        VALUES (?, ?, ?, ?, ?)
    """, (
        datos["comercio"],
        datos["fecha"],
        json.dumps(datos["items"], ensure_ascii=False), # Guardamos la lista como texto JSON
        datos["monto_total"],
        datos["categoria"]
    ))
    conn.commit()
    conn.close()

def exportar_a_excel(nombre_archivo="reporte_gastos.xlsx"):
    conn = sqlite3.connect(DB_NAME)
    # Leemos toda la tabla directamente con Pandas
    df = pd.read_sql_query("SELECT id, comercio, fecha, categoria, monto_total, items FROM comprobantes", conn)
    conn.close()
    
    df.to_excel(nombre_archivo, index=False)
    print(f"Reporte exportado correctamente a {nombre_archivo}")
    
def eliminar_comprobante(comprobante_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM comprobantes WHERE id = ?", (comprobante_id,))
    conn.commit()
    conn.close()