from sqlalchemy import create_engine, text
import logging

def conectar(config):
    try:
        conn_string = (
            f"postgresql+psycopg://{config.PG_USER}:{config.PG_PASSWORD}"
            f"@{config.PG_HOST}:{config.PG_PORT}/{config.PG_DATABASE}"
        )
        engine = create_engine(conn_string)
        return engine
    except Exception as e:
        logging.error(f"Error conexión: {e}")
        return None

def insertar_datos(df, engine, tabla):
    if df is None or df.empty:
        return

    try:
        with engine.connect() as conn:
            tabla_existe = engine.dialect.has_table(conn, tabla)

        if not tabla_existe:
            df.to_sql(tabla, engine, if_exists="replace", index=False)
            with engine.begin() as conn:
                conn.execute(text(f"ALTER TABLE {tabla} ADD CONSTRAINT uq_{tabla}_hash UNIQUE (hash)"))
            return

        # UPSERT
        columnas = df.columns.tolist()
        cols_sql = ", ".join([f'"{c}"' for c in columnas])
        placeholders = ", ".join([f':{c}' for c in columnas])
        update_set = ", ".join([f'"{c}" = EXCLUDED."{c}"' for c in columnas if c not in ("hash", "_completitud")])

        upsert_sql = text(f"""
            INSERT INTO {tabla} ({cols_sql})
            VALUES ({placeholders})
            ON CONFLICT (hash)
            DO UPDATE SET {update_set}
            WHERE EXCLUDED._completitud > {tabla}._completitud
        """)

        with engine.begin() as conn:
            conn.execute(upsert_sql, df.to_dict(orient="records"))
            
    except Exception as e:
        logging.error(f"❌ Error en carga SQL: {e}")
        raise