# hilos_error_acceso.py
import os, time, threading, random

# --- Bloqueo de archivo multiplataforma (no bloqueante) ---
if os.name == "nt":
    import msvcrt
    def try_lock(f):
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)  # no bloqueante
            return True
        except OSError:
            return False
    def unlock(f):
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
else:
    import fcntl
    def try_lock(f):
        try:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)  # no bloqueante
            return True
        except BlockingIOError:
            return False
    def unlock(f):
        fcntl.flock(f.fileno(), fcntl.LOCK_UN)

RUTA = "salida_concurrente.txt"

def trabajador_sin_sync(id_hilo: int):
    # Abrimos en a+ para escribir y mantener el descriptor vivo mientras "trabajamos"
    with open(RUTA, "a+", encoding="utf-8") as f:
        ok = try_lock(f)
        if not ok:
            # Error intencional por acceso concurrente
            raise RuntimeError(f"[Hilo {id_hilo}] Error de acceso: archivo en uso por otro hilo.")
        try:
            # Sección "crítica": escribir varias líneas y retener el bloqueo un rato
            for k in range(3):
                f.write(f"[Hilo {id_hilo}] línea {k}\n")
                f.flush()
                time.sleep(0.15 + random.random() * 0.1)
        finally:
            unlock(f)

def main():
    # Limpiar archivo de corridas previas
    open(RUTA, "w", encoding="utf-8").close()

    hilos = [threading.Thread(target=trabajador_sin_sync, args=(i,)) for i in range(6)]
    for h in hilos: h.start()

    # Observa que, sin sincronización, varios hilos deberían lanzar el RuntimeError
    errores = 0
    for h in hilos:
        try:
            h.join()
        except RuntimeError:
            errores += 1

    print("Ejecución terminada (sin sincronización). Revisa consola:")
    print("Esperado: al menos un RuntimeError por archivo en uso.")

if __name__ == "__main__":
    main()
