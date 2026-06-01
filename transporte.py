"""
transporte.py
Módulo de Optimización — Modelo de Transporte con PuLP
EGGROUTE — Sistema de Optimización de Distribución de Huevos
"""

import pulp
import pandas as pd
import numpy as np


def resolver_transporte(almacenes, ofertas, clientes, demandas, costos):
    """
    Resuelve el Problema de Transporte mediante Programación Lineal (PuLP).

    Parámetros
    ----------
    almacenes : list[str]   — nombres de los almacenes (orígenes)
    ofertas   : list[float] — oferta disponible en cada almacén
    clientes  : list[str]   — nombres de los clientes (destinos)
    demandas  : list[float] — demanda requerida de cada cliente
    costos    : list[list]  — matriz de costos (almacenes × clientes)

    Retorna
    -------
    dict con claves:
        status          : str   — "Óptimo", "Infactible", "Sin límite", "Error"
        costo_total     : float — costo total mínimo
        plan            : list  — [{"almacen", "cliente", "cantidad", "costo_unit"}]
        oferta_usada    : dict  — {almacen: cantidad_usada}
        demanda_cubierta: dict  — {cliente: cantidad_recibida}
        variables       : dict  — matriz de variables de decisión resueltas
        modelo_str      : str   — representación del modelo matemático
    """

    n_alm = len(almacenes)
    n_cli = len(clientes)

    # ── Verificación de balance ──────────────────────────────────────────────
    total_oferta = sum(ofertas)
    total_demanda = sum(demandas)

    costos_np = np.array(costos, dtype=float)
    almacenes_ext = list(almacenes)
    clientes_ext = list(clientes)
    ofertas_ext = list(ofertas)
    demandas_ext = list(demandas)
    costos_ext = costos_np.tolist()

    if total_oferta > total_demanda:
        # Cliente ficticio absorbe el exceso
        clientes_ext.append("Demanda Ficticia")
        demandas_ext.append(total_oferta - total_demanda)
        costos_ext = [row + [0.0] for row in costos_ext]
    elif total_demanda > total_oferta:
        # Almacén ficticio cubre el déficit
        almacenes_ext.append("Oferta Ficticia")
        ofertas_ext.append(total_demanda - total_oferta)
        costos_ext.append([0.0] * len(clientes_ext))

    # ── Modelo PuLP ──────────────────────────────────────────────────────────
    prob = pulp.LpProblem("EggRoute_Transporte", pulp.LpMinimize)

    # Variables de decisión: x[i][j] = cajas enviadas de almacén i a cliente j
    x = {}
    for i, alm in enumerate(almacenes_ext):
        for j, cli in enumerate(clientes_ext):
            x[i, j] = pulp.LpVariable(
                f"x_{i}_{j}", lowBound=0, cat="Continuous"
            )

    # Función objetivo: minimizar costo total
    prob += pulp.lpSum(
        costos_ext[i][j] * x[i, j]
        for i in range(len(almacenes_ext))
        for j in range(len(clientes_ext))
    ), "Costo_Total"

    # Restricciones de oferta
    for i, alm in enumerate(almacenes_ext):
        prob += (
            pulp.lpSum(x[i, j] for j in range(len(clientes_ext))) == ofertas_ext[i],
            f"Oferta_{i}",
        )

    # Restricciones de demanda
    for j, cli in enumerate(clientes_ext):
        prob += (
            pulp.lpSum(x[i, j] for i in range(len(almacenes_ext))) == demandas_ext[j],
            f"Demanda_{j}",
        )

    # ── Resolver ─────────────────────────────────────────────────────────────
    solver = pulp.PULP_CBC_CMD(msg=0)
    prob.solve(solver)

    status_map = {
        1: "Óptimo",
        -1: "Infactible",
        -2: "Sin límite",
        -3: "Indefinido",
        0: "No resuelto",
    }
    status = status_map.get(pulp.LpStatus[prob.status] and 1 if pulp.LpStatus[prob.status] == "Optimal" else -1, "Error")

    raw = pulp.LpStatus[prob.status]
    if raw == "Optimal":
        status = "Óptimo"
    elif raw == "Infeasible":
        status = "Infactible"
    elif raw == "Unbounded":
        status = "Sin límite"
    else:
        status = raw

    costo_total = pulp.value(prob.objective) or 0.0

    # ── Extraer solución ──────────────────────────────────────────────────────
    plan = []
    oferta_usada = {alm: 0.0 for alm in almacenes}
    demanda_cubierta = {cli: 0.0 for cli in clientes}

    variables = {}
    for i, alm in enumerate(almacenes_ext):
        for j, cli in enumerate(clientes_ext):
            val = pulp.value(x[i, j]) or 0.0
            variables[(alm, cli)] = val

            # Solo rutas reales (sin ficticias) con cantidad > 0
            if val > 1e-6 and alm in almacenes and cli in clientes:
                plan.append(
                    {
                        "almacen": alm,
                        "cliente": cli,
                        "cantidad": round(val, 2),
                        "costo_unit": costos[almacenes.index(alm)][clientes.index(cli)],
                        "costo_total_ruta": round(
                            val * costos[almacenes.index(alm)][clientes.index(cli)], 2
                        ),
                    }
                )
                oferta_usada[alm] = oferta_usada.get(alm, 0) + val
                demanda_cubierta[cli] = demanda_cubierta.get(cli, 0) + val

    # ── Construir representación del modelo ──────────────────────────────────
    modelo_str = _construir_modelo_str(
        almacenes, clientes, ofertas, demandas, costos
    )

    return {
        "status": status,
        "costo_total": round(costo_total, 2),
        "plan": plan,
        "oferta_usada": oferta_usada,
        "demanda_cubierta": demanda_cubierta,
        "variables": variables,
        "modelo_str": modelo_str,
        "balanceado": abs(total_oferta - total_demanda) < 1e-6,
        "total_oferta": total_oferta,
        "total_demanda": total_demanda,
    }


def _construir_modelo_str(almacenes, clientes, ofertas, demandas, costos):
    """Genera una representación legible del modelo matemático."""
    n = len(almacenes)
    m = len(clientes)

    lines = []
    lines.append("FORMULACIÓN MATEMÁTICA DEL MODELO DE TRANSPORTE")
    lines.append("=" * 60)
    lines.append("")
    lines.append("VARIABLES DE DECISIÓN:")
    lines.append("  xᵢⱼ = Cantidad de cajas enviadas del Almacén i al Cliente j")
    lines.append("")
    lines.append("FUNCIÓN OBJETIVO (Minimizar costo total):")
    terms = []
    for i, alm in enumerate(almacenes):
        for j, cli in enumerate(clientes):
            terms.append(f"  {costos[i][j]:.2f}·x({alm[:3]},{cli[:4]})")
    lines.append("  Z = " + " + ".join(terms[:4]))
    if len(terms) > 4:
        lines.append("      + " + " + ".join(terms[4:]))
    lines.append("")
    lines.append("RESTRICCIONES DE OFERTA (Supply Constraints):")
    for i, alm in enumerate(almacenes):
        expr = " + ".join([f"x({alm[:3]},{cli[:4]})" for cli in clientes])
        lines.append(f"  {expr} ≤ {ofertas[i]} cajas  [{alm}]")
    lines.append("")
    lines.append("RESTRICCIONES DE DEMANDA (Demand Constraints):")
    for j, cli in enumerate(clientes):
        expr = " + ".join([f"x({alm[:3]},{cli[:4]})" for alm in almacenes])
        lines.append(f"  {expr} ≥ {demandas[j]} cajas  [{cli}]")
    lines.append("")
    lines.append("RESTRICCIÓN DE NO NEGATIVIDAD:")
    lines.append("  xᵢⱼ ≥ 0  para todo i, j")
    lines.append("")
    lines.append("MÉTODO DE SOLUCIÓN: Simplex (via PuLP / CBC Solver)")

    return "\n".join(lines)


def validar_datos(almacenes, ofertas, clientes, demandas, costos):
    """
    Valida que los datos sean consistentes antes de optimizar.
    Retorna (ok: bool, mensajes: list[str])
    """
    errores = []
    advertencias = []

    if not almacenes:
        errores.append("No hay almacenes registrados.")
    if not clientes:
        errores.append("No hay clientes registrados.")

    for i, o in enumerate(ofertas):
        if o <= 0:
            errores.append(f"La oferta del almacén '{almacenes[i]}' debe ser positiva.")

    for j, d in enumerate(demandas):
        if d <= 0:
            errores.append(f"La demanda del cliente '{clientes[j]}' debe ser positiva.")

    if len(costos) != len(almacenes):
        errores.append(
            f"La matriz de costos tiene {len(costos)} filas pero hay {len(almacenes)} almacenes."
        )
    else:
        for i, row in enumerate(costos):
            if len(row) != len(clientes):
                errores.append(
                    f"La fila {i+1} de la matriz ({almacenes[i]}) tiene {len(row)} columnas pero hay {len(clientes)} clientes."
                )
            for j, c in enumerate(row):
                if c < 0:
                    errores.append(
                        f"El costo [{almacenes[i]}→{clientes[j]}] no puede ser negativo."
                    )

    total_oferta = sum(ofertas)
    total_demanda = sum(demandas)
    if abs(total_oferta - total_demanda) > 1e-6:
        advertencias.append(
            f"Problema desbalanceado: Oferta total ({total_oferta}) ≠ Demanda total ({total_demanda}). "
            "Se añadirá una variable ficticia automáticamente."
        )

    ok = len(errores) == 0
    return ok, errores, advertencias
