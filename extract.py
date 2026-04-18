import pandas as pd
import os
import logging

def obtener_archivos(ruta):
    return [f for f in os.listdir(ruta) if f.endswith(".xlsx")]

def leer_excel(ruta_archivo):
    try:
        # Columnas de fecha se leen con su tipo nativo (datetime o serial numérico)
        # El resto como string para evitar conversiones automáticas erróneas
        cols_fecha = [
            "FechaIngresoAlmacen", "FechaIngresoAlmacenDate", "ETDSolicitud",
            "FechaInicioRecepcion", "FechaFinRecepcion", 
            "Fecha_Inicio_RayosX", "Fecha_Fin_RayosX"
        ]

        # Primera pasada: leer todo como string para detectar columnas presentes
        df_check = pd.read_excel(ruta_archivo, nrows=0)
        cols_presentes = df_check.columns.tolist()

        # Construir dtype: string para todo, excepto fechas conocidas
        dtype_map = {
            col: str for col in cols_presentes if col not in cols_fecha
        }

        df = pd.read_excel(
            ruta_archivo,
            dtype=dtype_map,           # fechas quedan con su tipo nativo
            na_values=['', ' ']        # solo nulos reales, no 'nan'/'None' como string
        )

        logging.info(f"📄 Archivo leído: {ruta_archivo}")
        return df

    except Exception as e:
        logging.error(f"❌ Error leyendo {ruta_archivo}: {e}")
        return None