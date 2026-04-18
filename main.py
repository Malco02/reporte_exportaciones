import logging
import os
import config
from extract import obtener_archivos, leer_excel
from transform import limpiar_df, generar_hash
from load import conectar, insertar_datos
from utils import cargar_procesados, guardar_procesado

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def ejecutar_etl():
    logging.info("🚀 INICIANDO ETL PROFESIONAL")
    engine = conectar(config)
    if not engine: return

    archivos = obtener_archivos(config.RUTA_ARCHIVOS)
    procesados = cargar_procesados(config.ARCHIVOS_PROCESADOS)

    for archivo in archivos:
        if archivo in procesados: continue

        logging.info(f"--- Procesando: {archivo} ---")
        
        # 1. EXTRACT
        df = leer_excel(os.path.join(config.RUTA_ARCHIVOS, archivo))
        if df is None: continue

        # 2. TRANSFORM
        df = limpiar_df(df)
        df = generar_hash(df)
        if df is None: continue

        # 3. LOAD
        try:
            insertar_datos(df, engine, "reporte_expo_2")
            guardar_procesado(config.ARCHIVOS_PROCESADOS, archivo)
            logging.info(f"✅ Finalizado con éxito: {archivo}")
        except Exception:
            logging.error(f"💥 Fallo crítico en archivo: {archivo}")

    logging.info("🏁 ETL FINALIZADO")

if __name__ == "__main__":
    ejecutar_etl()