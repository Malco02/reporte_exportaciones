import logging
import pandas as pd
import numpy as np
def limpiar_df(df):
    try:
        # 1. Limpieza básica de espacios
        df = df.replace(r'^\s*$', None, regex=True)

        # 2. Definir columnas por tipo
        cols_fechas = [
            "FechaIngresoAlmacen", "FechaIngresoAlmacenDate", "ETDSolicitud",
            "FechaInicioRecepcion", "FechaFinRecepcion", "Fecha_Inicio_RayosX", "Fecha_Fin_RayosX"
        ]
        cols_numericas = [
            "AnioSalida", "MesSalida", "DiaSalida", "HoraSalida",
            "PesoRecibido", "BultosRecibidos", "PesoManifestado"
        ]

        # 3. Tratamiento de FECHAS
        for col in cols_fechas:
            if col not in df.columns:
                continue

            # Si pandas ya lo leyó como datetime nativo (desde Excel), solo validar rango
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                mask_invalida = (df[col].dt.year < 1900) | (df[col].dt.year > 2100)
                df.loc[mask_invalida, col] = pd.NaT
                continue

            # Para columnas que llegaron como string
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace(['nan', 'None', 'NaT', 'NaN', ''], None)

            # Matar el valor basura 48113
            df.loc[df[col].notna() & df[col].str.contains("48113", na=False), col] = None

            # Conversión segura
            df[col] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')

            # Validación de rango (Sanity Check)
            mask_invalida = (df[col].dt.year < 1900) | (df[col].dt.year > 2100)
            df.loc[mask_invalida, col] = pd.NaT

        # 4. Tratamiento de NÚMEROS
        for col in cols_numericas:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        return df

    except Exception as e:
        logging.error(f"❌ Error en transformación: {e}")
        return df

def generar_hash(df):
    try:
        # Asegurar que las columnas clave existan y no tengan nulos
        df["CodigoWarehouse"] = df["CodigoWarehouse"].astype(str).str.strip()
        df["IdIngresoExportacion"] = df["IdIngresoExportacion"].astype(str).str.strip()

        mascara_invalida = (
            df["CodigoWarehouse"].isin(["nan", "", "None", "None"]) |
            df["IdIngresoExportacion"].isin(["nan", "", "None", "None"])
        )
        
        df_clean = df[~mascara_invalida].copy()
        df_clean["hash"] = df_clean["CodigoWarehouse"] + "-" + df_clean["IdIngresoExportacion"]

        # Calcular completitud para el Upsert
        df_clean["_completitud"] = df_clean.notna().sum(axis=1)
        
        # Deduplicar en memoria antes de subir
        df_clean = (
            df_clean.sort_values("_completitud", ascending=False)
                    .drop_duplicates(subset=["hash"], keep="first")
        )
        df_clean = df_clean.where(pd.notnull(df_clean), None)
        logging.info(f"✅ Datos listos: {len(df_clean)} filas")
        df_clean = df_clean.replace(['nan', 'NaN', 'None', 'NaT'], np.nan)
# Asegurar que al final sean None (que SQL entiende como NULL)
        df_clean = df_clean.where(pd.notnull(df_clean), None)
        return df_clean
    except Exception as e:
        logging.error(f"❌ Error en generar_hash: {e}")
        return None