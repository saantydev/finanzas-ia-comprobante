import streamlit as st
import sqlite3
import pandas as pd
import io
from database import inicializar_db, guardar_comprobante, eliminar_comprobante, DB_NAME
from extractor import procesar_bytes

# 1. Configuración de página con estilo amplio
st.set_page_config(
    page_title="Finanzas IA | Extractor de Comprobantes",
    page_icon="🧾",
    layout="wide"
)

inicializar_db()

# Encabezado limpio
st.title("🧾 Finanzas IA — Gestión Inteligente de Comprobantes")
st.caption("Digitalizá tickets y facturas automáticamente con Inteligencia Artificial, almacená el historial en SQL y exportá reportes.")
st.divider()

# 2. Layout en dos columnas con buena proporción
col_izq, col_der = st.columns([1, 1.6], gap="large")

# ================= COLUMNA IZQUIERDA: CARGA =================
with col_izq:
    with st.container(border=True):
        st.subheader("📤 Cargar Comprobante")
        st.write("Subí una foto o PDF para extraer sus datos.")
        
        archivo_subido = st.file_uploader(
            "Seleccionar archivo",
            type=["jpg", "jpeg", "png", "webp", "pdf"],
            label_visibility="collapsed"
        )

        if archivo_subido is not None:
            if archivo_subido.type.startswith("image/"):
                st.image(archivo_subido, caption=f"Archivo: {archivo_subido.name}", use_container_width=True)
            else:
                st.info(f"📄 Documento PDF listo: **{archivo_subido.name}**")
            
            if st.button("✨ Procesar y Guardar", type="primary", use_container_width=True):
                with st.spinner("Leyendo comprobante con Gemini AI..."):
                    try:
                        bytes_archivo = archivo_subido.getvalue()
                        datos = procesar_bytes(bytes_archivo, archivo_subido.type)
                        guardar_comprobante(datos)
                        
                        st.toast("¡Comprobante guardado con éxito!", icon="✅")
                        
                        # Mostramos una tarjeta resumen con lo que entendió la IA
                        st.success(f"**{datos['comercio']}** — $ {datos['monto_total']:,.2f}")
                        with st.expander("Ver detalle extraído (JSON)"):
                            st.json(datos)
                            
                    except Exception as e:
                        st.error(f"No se pudo procesar el archivo: {e}")

# ================= COLUMNA DERECHA: DASHBOARD =================
with col_der:
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(
        "SELECT id, comercio, fecha, categoria, monto_total, items FROM comprobantes ORDER BY id DESC",
        conn
    )
    conn.close()

    if not df.empty:
        # 3. Tarjetas de Métricas (KPIs) en la parte superior
        kpi1, kpi2, kpi3 = st.columns(3)
        total_gastado = df["monto_total"].sum()
        cant_tickets = len(df)
        promedio_ticket = df["monto_total"].mean()

        kpi1.metric("💰 Gasto Total", f"$ {total_gastado:,.2f}")
        kpi2.metric("🧾 Comprobantes", f"{cant_tickets}")
        kpi3.metric("📈 Ticket Promedio", f"$ {promedio_ticket:,.2f}")

        st.write("") # Espaciado sutil

        # 4. Organización por Pestañas para no saturar la pantalla
        tab_historial, tab_graficos = st.tabs(["📋 Historial y Acciones", "📊 Análisis por Categoría"])

        with tab_historial:
            # Formateamos la tabla para que sea más legible (ocultando el ID técnico)
            df_visual = df[["comercio", "fecha", "categoria", "monto_total", "items"]].copy()
            df_visual.columns = ["Comercio", "Fecha", "Categoría", "Monto ($)", "Ítems"]
            
            st.dataframe(
                df_visual,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Monto ($)": st.column_config.NumberColumn(format="$ %.2f")
                }
            )

            # Botón de descarga y menú de eliminación lado a lado
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                buffer = io.BytesIO()
                df_visual.to_excel(buffer, index=False, engine="openpyxl")
                st.download_button(
                    label="📥 Exportar a Excel (.xlsx)",
                    data=buffer.getvalue(),
                    file_name="reporte_comprobantes.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

            # 5. Selector amigable para eliminar sin necesidad de saber el ID
            with st.expander("🗑️ Administrar / Eliminar comprobantes"):
                # Creamos un diccionario donde la clave es el texto legible y el valor es el ID real
                opciones_borrado = {
                    f"{row['comercio']} | {row['fecha']} | $ {row['monto_total']:,.2f} (Ref #{row['id']})": row['id']
                    for _, row in df.iterrows()
                }
                
                seleccion = st.selectbox(
                    "Seleccioná el comprobante que querés eliminar:",
                    options=list(opciones_borrado.keys())
                )
                
                if st.button("Confirmar eliminación", type="secondary"):
                    id_real = opciones_borrado[seleccion]
                    eliminar_comprobante(id_real)
                    st.toast("Registro eliminado", icon="🗑️")
                    st.rerun()

        with tab_graficos:
            st.subheader("Distribución de gastos por categoría")
            gastos_por_cat = df.groupby("categoria")["monto_total"].sum().sort_values(ascending=False)
            st.bar_chart(gastos_por_cat, color="#4F8BF9")

    else:
        with st.container(border=True):
            st.info("👋 **¡Bienvenido!** Todavía no tenés comprobantes cargados. Subí tu primer ticket en el panel de la izquierda para empezar a ver tus estadísticas.")