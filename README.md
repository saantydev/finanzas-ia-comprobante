# 🧾 Finanzas IA — Automatizador de Comprobantes y Facturas

Aplicación web desarrollada en Python que automatiza la extracción, estructuración y almacenamiento de datos provenientes de tickets y facturas (imágenes o PDF) utilizando Inteligencia Artificial Generativa.

## 🎯 Problema que resuelve
La carga manual de comprobantes en planillas de cálculo consume tiempo y es propensa a errores humanos. Este sistema permite digitalizar comprobantes en segundos, clasificarlos por categoría, persistirlos en una base de datos relacional y exportar reportes listos para contabilidad o control de gastos.

## 🛠️ Tecnologías y Arquitectura
* **Lenguaje:** Python 3
* **Inteligencia Artificial:** Google Gemini API (`google-genai`) con extracción de datos estructurados mediante esquemas estrictos (**Pydantic**) y patrón de tolerancia a fallos (*Fallback* automático entre modelos ante errores HTTP 503/429).
* **Base de Datos y Análisis:** SQLite (con consultas parametrizadas para prevenir SQL Injection) y **Pandas** para generación de métricas y exportación en memoria (`io.BytesIO`) a Excel (`.xlsx`).
* **Interfaz Web:** Streamlit.

## 📂 Estructura del Proyecto
* `app.py`: Interfaz web interactiva, dashboard de métricas y visualización de datos.
* `extractor.py`: Lógica de procesamiento de archivos en memoria y comunicación resiliente con la API de Gemini.
* `database.py`: Capa de persistencia en SQLite (operaciones CRUD).

## 🚀 Cómo ejecutarlo localmente
1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/saantydev/finanzas-ia-comprobantes.git](https://github.com/saantydev/finanzas-ia-comprobantes.git)
   cd finanzas-ia-comprobantes
2. Crear y activar el entorno virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Crear un archivo `.env` en la raíz con tu clave de Google AI Studio:
   ```env
   GEMINI_API_KEY=tu_api_key_aqui
   ```
5. Ejecutar la aplicación:
   ```bash
   streamlit run app.py
   ```