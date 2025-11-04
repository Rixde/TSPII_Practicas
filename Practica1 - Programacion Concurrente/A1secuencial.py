# secuencial_raices.py
import math
import time
from typing import List, Tuple

# Polinomio: P(x) = x^5 - 3x^3 + x - 1 (puedes cambiarlo)
COEFFS = [1, 0, -3, 0, 1, -1]  # x^5 + 0*x^4 - 3*x^3 + 0*x^2 + 1*x - 1

def horner(coeffs: List[float], x: float) -> float:
    """Evalúa P(x) por Horner."""
    res = 0.0
    for c in coeffs:
        res = res * x + c
    return res

def poly_derivative(coeffs: List[float]) -> List[float]:
    """Coeficientes de P'(x)."""
    n = len(coeffs) - 1
    return [coeffs[i] * (n - i) for i in range(n)]

def newton_raphson(coeffs: List[float], x0: float, tol=1e-10, max_iter=2000) -> Tuple[float, int, bool]:
    """Newton clásico desde x0."""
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
        # Simulamos un poco de carga (I/O) para que tarde:
        # En secuencial, esto bloquea todo el programa.
        time.sleep(0.003)
    return x, max_iter, False

def encontrar_raices(coeffs: List[float]) -> List[Tuple[float, bool]]:
    """Aplica Newton desde muchos puntos iniciales y acumula raíces aproximadas."""
    # 200 puntos iniciales en [-5, 5]
    starts = [(-5.0 + i * (10.0 / 199)) for i in range(200)]
    raices = []
    for i, x0 in enumerate(starts, 1):
        r, it, ok = newton_raphson(coeffs, x0)
        raices.append((r, ok))
        # (Aquí podrías 'imitar' progreso, pero la idea es mostrar que
        #  1) mientras corre este bucle, NO puedes animar nada externo.
        #  2) Todo ocurre en el mismo hilo.)
    return raices

def print_bar(percent: float, width=30):
    filled = int(width * percent)
    bar = "█" * filled + " " * (width - filled)
    print(f"\rProgreso: |{bar}| {percent*100:6.2f}%", end="")

def main():
    print("Cálculo secuencial de raíces con Newton-Raphson")
    print("(Observa que el 'main' se queda bloqueado; no hay animación en vivo)")
    t0 = time.time()
    # Intento de 'spinner' ANTES del cálculo:
    print("\nIntentando mostrar progreso...\n")
    # Pero en realidad el trabajo fuerte es abajo, y bloquea todo:
    raices = encontrar_raices(COEFFS)
    # Solo al FINAL podemos imprimir algo de “progreso”:
    print_bar(1.0)
    t1 = time.time()
    print("\nListo. Tiempo total: %.2f s" % (t1 - t0))

    # (Opcional) Filtrar raíces aproximadas únicas (tolerancia)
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
