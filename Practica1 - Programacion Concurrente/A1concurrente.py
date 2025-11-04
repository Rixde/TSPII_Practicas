# concurrente_raices.py
import math
import time
import threading
from queue import Queue, Empty
from typing import List, Tuple

COEFFS = [1, 0, -3, 0, 1, -1]  # P(x) = x^5 - 3x^3 + x - 1

def horner(coeffs: List[float], x: float) -> float:
    res = 0.0
    for c in coeffs:
        res = res * x + c
    return res

def poly_derivative(coeffs: List[float]) -> List[float]:
    n = len(coeffs) - 1
    return [coeffs[i] * (n - i) for i in range(n)]

def newton_raphson(coeffs: List[float], x0: float, tol=1e-10, max_iter=2000) -> Tuple[float, int, bool]:
    dcoeffs = poly_derivative(coeffs)
    x = x0
    for k in range(max_iter):
        fx = horner(coeffs, x)
        dfx = horner(dcoeffs, x)
        if abs(dfx) < 1e-14:
            return x, k, False
        x_new = x - fx / dfx
        if abs(x_new - x) < tol:
            return x_new, k + 1, True
        x = x_new
        # Simulamos un poco de latencia para notar el progreso:
        time.sleep(0.003)
    return x, max_iter, False

def trabajador(coeffs: List[float], q_progress: Queue, q_result: Queue):
    starts = [(-5.0 + i * (10.0 / 199)) for i in range(200)]
    raices = []
    total = len(starts)
    for i, x0 in enumerate(starts, 1):
        r, it, ok = newton_raphson(coeffs, x0)
        raices.append((r, ok))
        # Reporta progreso al hilo principal (0..1):
        q_progress.put(i / total)
    q_result.put(raices)

def print_bar(percent: float, width=30):
    filled = int(width * percent)
    bar = "█" * filled + " " * (width - filled)
    print(f"\rProgreso: |{bar}| {percent*100:6.2f}%", end="")

def main():
    print("Cálculo CONCURRENTE de raíces con Newton-Raphson")
    print("El cálculo corre en un hilo; el hilo principal actualiza la barra.")
    t0 = time.time()

    q_progress = Queue()
    q_result = Queue()
    hilo = threading.Thread(target=trabajador, args=(COEFFS, q_progress, q_result), daemon=False)
    hilo.start()

    percent = 0.0
    while hilo.is_alive() or not q_progress.empty():
        try:
            # Consume todos los updates disponibles sin bloquear:
            while True:
                percent = q_progress.get_nowait()
        except Empty:
            pass
        print_bar(percent)
        time.sleep(0.05)  # Ritmo de refresco de la barra

    hilo.join()
    print_bar(1.0)
    t1 = time.time()
    print("\nListo. Tiempo total: %.2f s" % (t1 - t0))

    raices = q_result.get()
    # Filtra raíces aproximadas únicas:
    uniq = []
    for r, ok in raices:
        if not ok:
            continue
        if all(abs(r - u) > 1e-4 for u in uniq):
            uniq.append(r)
    print("Raíces reales aproximadas (únicas):")
    for r in uniq:
        print(f"  x ≈ {r:.10f}")

if __name__ == "__main__":
    main()
