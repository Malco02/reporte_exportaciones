import os

def cargar_procesados(ruta):
    if not os.path.exists(ruta):
        return set()
    
    with open(ruta, "r") as f:
        return set(f.read().splitlines())


def guardar_procesado(ruta, archivo):
    with open(ruta, "a") as f:
        f.write(archivo + "\n")