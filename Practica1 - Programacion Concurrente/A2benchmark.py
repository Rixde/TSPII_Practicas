# benchmark_raices.py
import time
import math
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple

# ------------------------------
# Configuración
# ------------------------------
COEFFS = [1, 0, -3, 0, 1, -1]  # P(x) = x^5 - 3x^3 + x - 1
NUM_INITS = 200                 # puntos iniciales por ejecución
IO_LATENCY_S = 0.003            # latencia artificial por iteración (simula I/O). Pon 0.0 para CPU puro.
MAX_ITERS = 2000
TOL = 1e-10

# ------------------------------
# Núcleo numérico (Newton-Raphson)
# ------------------------------
def horner(coeffs: List[float], x: float) -> float:
    r = 0.0
    for c in coeffs:
        r = r * x + c
    return r

def poly_derivative(coeffs: List[float]) -> List[float]:
    n = len(coeffs) - 1
    return [coeffs[i] * (n - i) for i in range(n)]

def newton_raphson(coeffs: List[float], x0: float, tol=TOL, max_iter=MAX_ITERS) -> Tuple[float, int, bool]:
    dcoeffs = poly_derivative(coeffs)
    x = x0
    for k in range(max_iter):
        fx = horner(coeffs, x)
        dfx = horner(dcoeffs, x)
        if abs(dfx) < 1e-14:
            return x, k, False
        x_new = x - fx / dfx
        if abs(x_new - x) < tol:
            # Latencia tipo I/O simulada (permite que threads se solapen)
            if IO_LATENCY_S > 0:
                time.sleep(IO_LATENCY_S)
            return x_new, k + 1, True
        x = x_new
        if IO_LATENCY_S > 0:
            time.sleep(IO_LATENCY_S)
    return x, max_iter, False

def ejecutar_una_vez(coeffs: List[float]) -> List[Tuple[float, bool]]:
    starts = [(-5.0 + i * (10.0 / (NUM_INITS - 1))) for i in range(NUM_INITS)]
    results = []
    uniq = []
    for x0 in starts:
        r, it, ok = newton_raphson(coeffs, x0)
        results.append((r, ok))
    # Opcional: filtrar raíces únicas (no afecta el tiempo de forma relevante)
    for r, ok in results:
        if not ok:
            continue
        if all(abs(r - u) > 1e-4 for u in uniq):
            uniq.append(r)
    return [(u, True) for u in uniq]

# ------------------------------
# Corridas: secuencial vs concurrente
# ------------------------------
def correr_secuencial(repeticiones: int) -> float:
    t0 = time.perf_counter()
    for _ in range(repeticiones):
        ejecutar_una_vez(COEFFS)
    return time.perf_counter() - t0

def correr_concurrente(repeticiones: int, max_workers: int | None = None) -> float:
    # max_workers: si es None, Python elige. Para máquinas con muchos núcleos,
    # usar algo moderado (p.ej. 8 o 16) evita overhead innecesario.
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [ex.submit(ejecutar_una_vez, COEFFS) for _ in range(repeticiones)]
        for _ in as_completed(futures):
            pass
    return time.perf_counter() - t0

# ------------------------------
# Experimento principal
# ------------------------------
def main(N: int = 4, max_workers: int | None = None):
    print("\n== Benchmark Newton-Raphson (raíces de polinomio) ==")
    print(f"NUM_INITS={NUM_INITS}, IO_LATENCY_S={IO_LATENCY_S}, MAX_ITERS={MAX_ITERS}")
    print(f"Workers (concurrente) = {max_workers}\n")
    encabezado = f"{'Rep':>5} | {'Secuencial (s)':>14} | {'Concurrente (s)':>16} | {'Speedup':>7}"
    print(encabezado)
    print("-" * len(encabezado))

    for k in [1, 2, 3, 4, 5]:
        R = k * N
        t_seq = correr_secuencial(R)
        t_conc = correr_concurrente(R, max_workers=max_workers)
        speedup = t_seq / t_conc if t_conc > 0 else float('inf')
        print(f"{R:5d} | {t_seq:14.4f} | {t_conc:16.4f} | {speedup:7.2f}")

    print("\nNotas:")
    print("- Con IO_LATENCY_S > 0, el caso concurrente suele escalar SUB-lineal (mejor que lineal) en tiempo total")
    print("  porque solapa esperas entre hilos. Deberías ver speedup > 1.")
    print("- Si pones IO_LATENCY_S = 0.0 (CPU puro), los hilos NO aceleran: tiempos ~lineales y speedup ≈ 1 o < 1.")
    print("- Ajusta max_workers si quieres limitar el grado de concurrencia (p.ej., 8, 12, 16).")

if __name__ == "__main__":
    # Cambia N de acuerdo con tu máquina; N=4 o 5 es un buen inicio.
    main(N=4, max_workers=None)
