"""
utils.py
Utilidades de visualización y helpers para EGGROUTE
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ── Paleta corporativa ────────────────────────────────────────────────────────
GRIS_OSCURO = "#263238"
NARANJA = "#FB8C00"
VERDE = "#43A047"
ROJO = "#E53935"
AZUL = "#1976D2"
GRIS_CLARO = "#F5F5F5"
BLANCO = "#FFFFFF"
NARANJA_CLARO = "#FFE0B2"
GRIS_MEDIO = "#546E7A"

COLORES_ALMACENES = [NARANJA, "#E65100", "#FF6F00", "#F9A825", "#F57F17"]
COLORES_CLIENTES = [AZUL, "#0D47A1", "#1565C0", "#1976D2", "#1E88E5", "#42A5F5"]


def grafico_distribucion_clientes(plan, clientes):
    """Gráfico de barras: cajas distribuidas por cliente."""
    df = pd.DataFrame(plan)
    if df.empty:
        return go.Figure()

    por_cliente = df.groupby("cliente")["cantidad"].sum().reset_index()
    por_cliente = por_cliente.sort_values("cantidad", ascending=True)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=por_cliente["cantidad"],
            y=por_cliente["cliente"],
            orientation="h",
            marker=dict(
                color=NARANJA,
                line=dict(color=GRIS_OSCURO, width=0.5),
            ),
            text=por_cliente["cantidad"].apply(lambda v: f"{v:,.0f} cajas"),
            textposition="outside",
            textfont=dict(size=12, color=GRIS_OSCURO),
            hovertemplate="<b>%{y}</b><br>Cantidad: %{x:,.0f} cajas<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text="Distribución de Cajas por Cliente",
            font=dict(size=16, color=GRIS_OSCURO, family="Georgia, serif"),
            x=0.0,
        ),
        xaxis=dict(
            title="Cajas de Huevos",
            gridcolor="#ECEFF1",
            showgrid=True,
        ),
        yaxis=dict(title=""),
        plot_bgcolor=BLANCO,
        paper_bgcolor=BLANCO,
        font=dict(family="Segoe UI, Arial", color=GRIS_OSCURO),
        margin=dict(l=20, r=80, t=50, b=40),
        height=320 + len(por_cliente) * 30,
    )
    return fig


def grafico_participacion_almacenes(plan, almacenes):
    """Gráfico de dona: participación por almacén."""
    df = pd.DataFrame(plan)
    if df.empty:
        return go.Figure()

    por_alm = df.groupby("almacen")["cantidad"].sum().reset_index()

    fig = go.Figure(
        go.Pie(
            labels=por_alm["almacen"],
            values=por_alm["cantidad"],
            hole=0.52,
            marker=dict(
                colors=COLORES_ALMACENES[: len(por_alm)],
                line=dict(color=BLANCO, width=2),
            ),
            textinfo="label+percent",
            textfont=dict(size=13),
            hovertemplate="<b>%{label}</b><br>%{value:,.0f} cajas (%{percent})<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text="Participación por Almacén",
            font=dict(size=16, color=GRIS_OSCURO, family="Georgia, serif"),
            x=0.0,
        ),
        plot_bgcolor=BLANCO,
        paper_bgcolor=BLANCO,
        font=dict(family="Segoe UI, Arial", color=GRIS_OSCURO),
        legend=dict(orientation="v", x=1.0, y=0.5),
        margin=dict(l=20, r=20, t=50, b=20),
        height=340,
        annotations=[
            dict(
                text="Almacenes",
                x=0.5, y=0.5,
                font=dict(size=13, color=GRIS_MEDIO),
                showarrow=False,
            )
        ],
    )
    return fig


def grafico_sankey(plan, almacenes, clientes):
    """Diagrama Sankey: flujo completo de distribución."""
    df = pd.DataFrame(plan)
    if df.empty:
        return go.Figure()

    nodos = list(almacenes) + list(clientes)
    nodo_idx = {n: i for i, n in enumerate(nodos)}

    sources = [nodo_idx[row["almacen"]] for _, row in df.iterrows()]
    targets = [nodo_idx[row["cliente"]] for _, row in df.iterrows()]
    values = [row["cantidad"] for _, row in df.iterrows()]
    labels_link = [
        f"{row['almacen']} → {row['cliente']}: {row['cantidad']:,.0f} cajas"
        for _, row in df.iterrows()
    ]

    colores_nodo = (
        COLORES_ALMACENES[: len(almacenes)] + COLORES_CLIENTES[: len(clientes)]
    )

    fig = go.Figure(
        go.Sankey(
            arrangement="snap",
            node=dict(
                pad=20,
                thickness=22,
                line=dict(color=GRIS_OSCURO, width=0.8),
                label=nodos,
                color=colores_nodo,
                hovertemplate="<b>%{label}</b><br>Total: %{value:,.0f} cajas<extra></extra>",
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values,
                label=labels_link,
                color=[f"rgba(251,140,0,0.35)"] * len(sources),
                hovertemplate="%{label}<extra></extra>",
            ),
        )
    )

    fig.update_layout(
        title=dict(
            text="Flujo Óptimo de Distribución — Sankey",
            font=dict(size=16, color=GRIS_OSCURO, family="Georgia, serif"),
            x=0.0,
        ),
        font=dict(family="Segoe UI, Arial", size=12, color=GRIS_OSCURO),
        plot_bgcolor=BLANCO,
        paper_bgcolor=BLANCO,
        margin=dict(l=20, r=20, t=55, b=20),
        height=420,
    )
    return fig


def grafico_calor_costos(almacenes, clientes, costos):
    """Mapa de calor de la matriz de costos."""
    z = np.array(costos)
    text = [[f"Bs {v:.2f}" for v in row] for row in z]

    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=clientes,
            y=almacenes,
            text=text,
            texttemplate="%{text}",
            textfont=dict(size=13, color=BLANCO),
            colorscale=[
                [0.0, "#E3F2FD"],
                [0.5, NARANJA],
                [1.0, "#B71C1C"],
            ],
            showscale=True,
            colorbar=dict(
                title=dict(text="Bs/caja", side="right"),
                thickness=14,
            ),
            hovertemplate="<b>%{y} → %{x}</b><br>Costo: Bs %{z:.2f}/caja<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(
            text="Mapa de Calor — Costos de Transporte",
            font=dict(size=15, color=GRIS_OSCURO, family="Georgia, serif"),
            x=0.0,
        ),
        xaxis=dict(title="Clientes", tickfont=dict(size=11)),
        yaxis=dict(title="Almacenes", tickfont=dict(size=11)),
        plot_bgcolor=BLANCO,
        paper_bgcolor=BLANCO,
        font=dict(family="Segoe UI, Arial", color=GRIS_OSCURO),
        margin=dict(l=20, r=20, t=50, b=60),
        height=280 + len(almacenes) * 40,
    )
    return fig


def grafico_barras_oferta_demanda(almacenes, ofertas, oferta_usada, clientes, demandas, demanda_cubierta):
    """Gráfico comparativo oferta disponible vs usada / demanda requerida vs cubierta."""
    fig = go.Figure()

    # Oferta
    fig.add_trace(go.Bar(
        name="Oferta Disponible",
        x=almacenes,
        y=ofertas,
        marker_color=GRIS_MEDIO,
        opacity=0.6,
    ))
    fig.add_trace(go.Bar(
        name="Oferta Utilizada",
        x=almacenes,
        y=[oferta_usada.get(a, 0) for a in almacenes],
        marker_color=NARANJA,
    ))

    fig.update_layout(
        barmode="overlay",
        title=dict(
            text="Oferta: Disponible vs Utilizada",
            font=dict(size=14, color=GRIS_OSCURO),
        ),
        plot_bgcolor=BLANCO,
        paper_bgcolor=BLANCO,
        font=dict(family="Segoe UI, Arial", color=GRIS_OSCURO),
        legend=dict(orientation="h", y=-0.2),
        height=280,
        margin=dict(l=10, r=10, t=45, b=60),
    )
    return fig
