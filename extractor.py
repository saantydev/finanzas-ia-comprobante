import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from database import inicializar_db, guardar_comprobante, exportar_a_excel, eliminar_comprobante
from google.genai.errors import APIError

# Carga las variables del archivo .env
load_dotenv()

class Comprobante(BaseModel):
    comercio: str
    fecha: str
    items: list[str]
    monto_total: float
    categoria: str

def procesar_archivo(ruta_archivo: str):
    path = Path(ruta_archivo)
    
    # Detectamos el tipo de archivo dinámicamente (soporta webp, jpg, png y pdf)
    extensiones = {
        ".webp": "image/webp",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".pdf": "application/pdf"
    }
    mime_type = extensiones.get(path.suffix.lower())
    if not mime_type:
        raise ValueError(f"Formato no soportado: {path.suffix}")

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    
    archivo = types.Part.from_bytes(
        data=path.read_bytes(),
        mime_type=mime_type,
    )

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[
            archivo,
            "Extraé los datos principales de este comprobante. Si algún dato no aparece, poné 'No especificado' o 0."
        ],
        config={
            "response_mime_type": "application/json",
            "response_schema": Comprobante,
        },
    )
    
    # Convertimos el texto JSON en un diccionario de Python
    return json.loads(response.text)
def procesar_bytes(contenido_bytes: bytes, mime_type: str) -> dict:
    """Procesa un archivo desde memoria RAM con respaldo automático entre modelos."""
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    
    archivo = types.Part.from_bytes(
        data=contenido_bytes,
        mime_type=mime_type,
    )

    # Lista de modelos en orden de prioridad (si el primero está saturado, pasa al siguiente)
    modelos_disponibles = [
        "gemini-3.1-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite"
    ]

    ultimo_error = None

    for modelo in modelos_disponibles:
        try:
            response = client.models.generate_content(
                model=modelo,
                contents=[
                    archivo,
                    "Extraé los datos principales de este comprobante. Si algún dato no aparece, poné 'No especificado' o 0."
                ],
                config={
                    "response_mime_type": "application/json",
                    "response_schema": Comprobante,
                },
            )
            # Si funcionó, devolvemos el resultado inmediatamente y salimos del bucle
            return json.loads(response.text)
            
        except APIError as e:
            ultimo_error = e
            # Si el error es 503 (saturado) o 429 (muchas peticiones), probamos el siguiente modelo
            if e.code in (503, 429):
                print(f"Modelo {modelo} ocupado (Error {e.code}). Probando respaldo...")
                time.sleep(1.5)
                continue
            else:
                # Si es otro error (ej. 400 archivo corrupto o 403 clave inválida), cortamos directo
                raise e

    # Si probó todos los modelos y todos estaban saturados, lanzamos el último error
    raise ultimo_error