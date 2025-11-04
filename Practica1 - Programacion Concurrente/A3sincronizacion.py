# A3sincronizacion_ok.py
import os
import time
import threading
import random

DATA_PATH = "salida_concurrente_sync.txt"
LOCK_PATH = DATA_PATH + ".lock"   # archivo separado SOLO para el candado
mutex = threading.Lock()          # opcional: ordena los hilos dentro del proceso

# --- utilidades de lock multiplataforma sobre el LOCK_PATH ---
if os.name == "nt":
    import msvcrt

    def lock_file_blocking(flock):
        """
        Bloqueo EXCLUSIVO bloqueante sobre el lockfile.
        Siempre bloqueamos el PRIMER byte (offset 0) y nunca escribimos en este file.
        """
        # garantizamos offset conocido (0) ANTES de bloquear
        flock.seek(0, os.SEEK_SET)
        # bloqueo bloqueante: reintenta hasta obtenerlo
        while True:
            try:
                msvcrt.locking(flock.fileno(), msvcrt.LK_LOCK, 1)  # bloquea 1 byte
                return
            except OSError:
                time.sleep(0.005)

    def unlock_file(flock):
        # liberamos EXACTAMENTE la misma región (offset 0, len 1)
        flock.seek(0, os.SEEK_SET)
        msvcrt.locking(flock.fileno(), msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def lock_file_blocking(flock):
        fcntl.flock(flock.fileno(), fcntl.LOCK_EX)

    def unlock_file(flock):
        fcntl.flock(flock.fileno(), fcntl.LOCK_UN)

def ensure_lockfile():
    # crea el archivo de candado si no existe; nunca escribimos en él
    if not os.path.exists(LOCK_PATH):
        with open(LOCK_PATH, "wb") as _:
            pass

def trabajador_con_sync(id_hilo: int):
    """
    Cada hilo:
      1) Abre el lockfile y toma un candado EXCLUSIVO bloqueante (región fija).
      2) Mientras posee el candado, abre el archivo de DATOS y escribe.
      3) Libera el candado y cierra todo.
    Con esto:
      - El lock NO depende de punteros que se mueven por escribir.
      - Evitamos PermissionError en Windows.
    """
    ensure_lockfile()
    with open(LOCK_PATH, "r+b") as flock:
        # (opcional) también usamos un mutex de proceso para orden limpio
        with mutex:
            lock_file_blocking(flock)
            try:
                # ahora acceso exclusivo garantizado al recurso "archivo de datos"
                with open(DATA_PATH, "a+", encoding="utf-8") as fdata:
                    for k in range(3):
                        fdata.write(f"[Hilo {id_hilo}] línea {k}\n")
                        fdata.flush()
                        time.sleep(0.15 + random.random() * 0.1)
            finally:
                unlock_file(flock)

def main():
    # limpiar salida anterior
    open(DATA_PATH, "w", encoding="utf-8").close()

    # lanza varios hilos: ninguno debe fallar
    hilos = [threading.Thread(target=trabajador_con_sync, args=(i,)) for i in range(6)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    print("Ejecución terminada (con sincronización, lockfile).")
    print("Esperado: sin errores; todos los hilos escriben ordenadamente en", DATA_PATH)

if __name__ == "__main__":
    main()
