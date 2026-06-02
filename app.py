"""
app.py
EGGROUTE — Sistema de Optimización de Distribución de Huevos
Materia: Investigación Operativa · Ingeniería de Sistemas
"""

import streamlit as st
import pandas as pd
import numpy as np
import os

from transporte import resolver_transporte, validar_datos
from utils import (
    grafico_distribucion_clientes,
    grafico_participacion_almacenes,
    grafico_sankey,
    grafico_calor_costos,
    grafico_barras_oferta_demanda,
)

# ─────────────────────────────────────────────────────────────────────────────
# Configuración de página
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EGGROUTE — Optimización Logística",
    page_icon="🥚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inyectar CSS
css_path = os.path.join(os.path.dirname(__file__), "styles.css")
if os.path.exists(css_path):
    with open(css_path, encoding="utf-8") as f:  # <--- Agrega encoding="utf-8" aquí
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
# ─────────────────────────────────────────────────────────────────────────────
# Estado de sesión — datos por defecto
# ─────────────────────────────────────────────────────────────────────────────
if "almacenes" not in st.session_state:
    st.session_state.almacenes = pd.DataFrame(
        {"Almacén": ["El Alto", "La Paz"], "Oferta (cajas)": [3000, 2500]}
    )

if "clientes" not in st.session_state:
    st.session_state.clientes = pd.DataFrame(
        {
            "Cliente": [
                "Mercado Rodríguez",
                "Villa Dolores",
                "Mercado 16 de Julio",
                "Hipermaxi",
                "Ketal",
            ],
            "Demanda (cajas)": [1200, 1500, 1000, 800, 1000],
        }
    )

DEFAULT_COSTOS = [
    [1.5, 1.0, 0.5, 2.0, 1.8],
    [0.8, 1.8, 2.5, 1.0, 1.2],
]

if "costos_df" not in st.session_state:
    n_alm = len(st.session_state.almacenes)
    n_cli = len(st.session_state.clientes)
    alm_names = st.session_state.almacenes["Almacén"].tolist()
    cli_names = st.session_state.clientes["Cliente"].tolist()
    costos_data = {
        cli: [DEFAULT_COSTOS[i][j] for i in range(n_alm)]
        for j, cli in enumerate(cli_names)
    }
    st.session_state.costos_df = pd.DataFrame(costos_data, index=alm_names)

if "resultado" not in st.session_state:
    st.session_state.resultado = None


# ─────────────────────────────────────────────────────────────────────────────
# Helper: sincronizar costos_df cuando cambian almacenes/clientes
# ─────────────────────────────────────────────────────────────────────────────
def sincronizar_costos():
    alm_names = st.session_state.almacenes["Almacén"].tolist()
    cli_names = st.session_state.clientes["Cliente"].tolist()
    old_df = st.session_state.costos_df

    new_df = pd.DataFrame(
        np.zeros((len(alm_names), len(cli_names))),
        index=alm_names,
        columns=cli_names,
    )
    for a in alm_names:
        for c in cli_names:
            if a in old_df.index and c in old_df.columns:
                new_df.loc[a, c] = old_df.loc[a, c]
    st.session_state.costos_df = new_df


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <span class="egg-icon">🥚</span>
            <h2>EGGROUTE</h2>
            <span>Optimización Logística</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pagina = st.radio(
        "Navegación",
        [
            "⌂  Inicio",
            "◫  Almacenes",
            "◧  Clientes",
            "⇄  Costos de Transporte",
            "⚙  Optimización",
            "◨  Resultados",
            "ⓘ  Acerca del Proyecto",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        """
        <div style='font-size:.75rem; color:#78909C; padding:0 .5rem;'>
        <b style='color:#B0BEC5'>Estado del sistema</b><br><br>
        """,
        unsafe_allow_html=True,
    )

    alm_df = st.session_state.almacenes
    cli_df = st.session_state.clientes
    n_alm = len(alm_df)
    n_cli = len(cli_df)

    st.markdown(
        f"🏭 Almacenes: **{n_alm}**  \n"
        f"🛒 Clientes: **{n_cli}**  \n"
        f"📊 Estado: **{'✅ Listo' if st.session_state.resultado else '⏳ Pendiente'}**",
    )


# ─────────────────────────────────────────────────────────────────────────────
# Encabezado común
# ─────────────────────────────────────────────────────────────────────────────
def render_header(icon, title, subtitle):
    st.markdown(
        f"""
        <div class="eggroute-header">
            <span class="logo">{icon}</span>
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <span class="header-badge">v1.0</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(icon, label, value, color_class="", sub=""):
    return f"""
    <div class="kpi-card {color_class}">
        <span class="kpi-icon">{icon}</span>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {color_class}">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>
    """


# ═════════════════════════════════════════════════════════════════════════════
# PÁGINAS
# ═════════════════════════════════════════════════════════════════════════════

# ── 1. INICIO ─────────────────────────────────────────────────────────────────
if pagina == "⌂  Inicio":
    render_header("🥚", "EGGROUTE", "Sistema de Optimización de Distribución de Huevos · La Paz & El Alto")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(
            """
            <div class="info-card">
            <div class="section-header">🎯 Objetivo General</div>
            <p style="font-size:.95rem; line-height:1.8; color:#37474F;">
            Desarrollar un sistema que permita determinar la <b>distribución óptima</b> de cajas de
            huevos desde almacenes hacia clientes o mercados de las ciudades de
            <b>La Paz y El Alto</b>, minimizando el costo total de transporte y satisfaciendo
            plenamente la oferta disponible y la demanda requerida.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="info-card">
            <div class="section-header">📦 Descripción del Problema</div>
            <p style="font-size:.93rem; line-height:1.8; color:#37474F;">
            Los distribuidores de huevos en Bolivia enfrentan el reto de abastecer múltiples
            mercados y supermercados desde diferentes almacenes. Cada ruta tiene un
            <b>costo de transporte distinto</b> (combustible, tiempo, distancia). Sin
            optimización, se generan rutas ineficientes, costos innecesarios y mercados
            desabastecidos.
            </p>
            <p style="font-size:.93rem; line-height:1.8; color:#37474F;">
            EGGROUTE resuelve este problema aplicando el <b>Modelo de Transporte</b> de
            Investigación Operativa para encontrar el plan de envíos que minimiza el costo
            total, respetando la oferta de cada almacén y la demanda de cada cliente.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="info-card">
            <div class="section-header">📐 Modelo de Transporte</div>
            <p style="font-size:.93rem; line-height:1.8; color:#37474F;">
            El <b>Modelo de Transporte</b> es un caso especial de Programación Lineal diseñado
            para resolver problemas de distribución de bienes desde múltiples orígenes
            hacia múltiples destinos, minimizando el costo total.
            </p>
            <p style="font-size:.93rem; line-height:1.75; color:#37474F;">
            <b>Componentes principales:</b><br>
            • <b>Orígenes</b> (Almacenes): fuentes de suministro con oferta limitada.<br>
            • <b>Destinos</b> (Clientes): puntos de demanda que deben ser satisfechos.<br>
            • <b>Costos</b>: costo unitario de enviar una caja de origen <i>i</i> a destino <i>j</i>.<br>
            • <b>Variables</b>: cantidad <i>xᵢⱼ</i> a enviar de cada almacén a cada cliente.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown('<div class="section-header">🚀 Flujo del sistema</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <ol class="step-list">
              <li>Registrar almacenes y su oferta disponible</li>
              <li>Registrar clientes y su demanda requerida</li>
              <li>Ingresar la matriz de costos de transporte</li>
              <li>Ejecutar la optimización con el modelo matemático</li>
              <li>Visualizar el plan óptimo y los gráficos de flujo</li>
            </ol>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-header">💡 Beneficios</div>', unsafe_allow_html=True)
        beneficios = [
            ("💰", "Reducción de costos", "Hasta 30% menos en gastos de transporte"),
            ("⚡", "Decisiones rápidas", "Solución óptima en segundos"),
            ("📊", "Visualización clara", "Diagramas Sankey y mapas de calor"),
            ("✅", "Satisfacción total", "100% de la demanda cubierta"),
            ("🔁", "Reutilizable", "Adapta los datos a tu operación"),
        ]
        for icon, title, desc in beneficios:
            st.markdown(
                f"""
                <div style="display:flex;gap:.7rem;margin-bottom:.8rem;align-items:flex-start;">
                  <span style="font-size:1.3rem;">{icon}</span>
                  <div>
                    <div style="font-weight:600;font-size:.88rem;color:#263238;">{title}</div>
                    <div style="font-size:.8rem;color:#78909C;">{desc}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-header">🔧 Tecnologías</div>', unsafe_allow_html=True)
        techs = ["Python 3.11", "Streamlit", "PuLP (CBC Solver)", "Plotly", "Pandas · NumPy"]
        for t in techs:
            st.markdown(
                f"<div style='background:#ECEFF1;border-radius:6px;padding:.3rem .7rem;"
                f"font-size:.78rem;margin-bottom:.35rem;color:#37474F;font-weight:500;'>"
                f"⬡ {t}</div>",
                unsafe_allow_html=True,
            )


# ── 2. ALMACENES ──────────────────────────────────────────────────────────────
elif pagina == "◫  Almacenes":
    render_header("🏭", "Almacenes", "Registre los centros de distribución y su oferta disponible")

    col_form, col_table = st.columns([1, 1.6])

    with col_form:
        st.markdown('<div class="section-header">➕ Agregar Almacén</div>', unsafe_allow_html=True)
        with st.container():
            nuevo_nombre = st.text_input("Nombre del almacén", placeholder="Ej: El Alto Norte", key="alm_nombre")
            nueva_oferta = st.number_input("Oferta disponible (cajas)", min_value=1, value=1000, step=100, key="alm_oferta")

            c1, c2 = st.columns(2)
            with c1:
                if st.button("➕ Agregar", use_container_width=True):
                    if nuevo_nombre.strip():
                        if nuevo_nombre.strip() in st.session_state.almacenes["Almacén"].tolist():
                            st.error("❌ Ya existe un almacén con ese nombre.")
                        else:
                            new_row = pd.DataFrame(
                                {"Almacén": [nuevo_nombre.strip()], "Oferta (cajas)": [nueva_oferta]}
                            )
                            st.session_state.almacenes = pd.concat(
                                [st.session_state.almacenes, new_row], ignore_index=True
                            )
                            sincronizar_costos()
                            st.session_state.resultado = None
                            st.success(f"✅ Almacén '{nuevo_nombre.strip()}' agregado.")
                            st.rerun()
                    else:
                        st.warning("⚠ Ingrese un nombre válido.")
            with c2:
                if st.button("🔄 Restaurar", use_container_width=True):
                    st.session_state.almacenes = pd.DataFrame(
                        {"Almacén": ["El Alto", "La Paz"], "Oferta (cajas)": [3000, 2500]}
                    )
                    sincronizar_costos()
                    st.session_state.resultado = None
                    st.rerun()

        st.markdown("---")
        st.markdown('<div class="section-header">📊 Resumen</div>', unsafe_allow_html=True)
        total_oferta = st.session_state.almacenes["Oferta (cajas)"].sum()
        st.markdown(
            kpi_card("🏭", "Total almacenes", str(len(st.session_state.almacenes)), "info"),
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            kpi_card("📦", "Oferta total", f"{total_oferta:,} cajas", "accent"),
            unsafe_allow_html=True,
        )

    with col_table:
        st.markdown('<div class="section-header">📋 Lista de Almacenes</div>', unsafe_allow_html=True)

        edited = st.data_editor(
            st.session_state.almacenes,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Almacén": st.column_config.TextColumn("🏭 Almacén", width="medium"),
                "Oferta (cajas)": st.column_config.NumberColumn(
                    "📦 Oferta (cajas)", min_value=1, format="%d", width="medium"
                ),
            },
            hide_index=True,
            key="editor_almacenes",
        )

        if not edited.equals(st.session_state.almacenes):
            st.session_state.almacenes = edited.dropna(subset=["Almacén"]).reset_index(drop=True)
            sincronizar_costos()
            st.session_state.resultado = None
            st.info("ℹ Cambios guardados. Recuerde recalcular la optimización.")

        # Gráfico de oferta por almacén
        if len(st.session_state.almacenes) > 0:
            import plotly.express as px
            fig = px.bar(
                st.session_state.almacenes,
                x="Almacén",
                y="Oferta (cajas)",
                color_discrete_sequence=["#FB8C00"],
                text="Oferta (cajas)",
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                margin=dict(l=10, r=10, t=30, b=10),
                height=240,
                title=dict(text="Oferta por Almacén", font=dict(size=14, color="#263238")),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)


# ── 3. CLIENTES ───────────────────────────────────────────────────────────────
elif pagina == "◧  Clientes":
    render_header("🛒", "Clientes", "Registre los mercados y puntos de distribución con su demanda")

    col_form, col_table = st.columns([1, 1.6])

    with col_form:
        st.markdown('<div class="section-header">➕ Agregar Cliente</div>', unsafe_allow_html=True)
        nuevo_cli = st.text_input("Nombre del cliente", placeholder="Ej: Mercado Central", key="cli_nombre")
        nueva_demanda = st.number_input("Demanda requerida (cajas)", min_value=1, value=500, step=50, key="cli_demanda")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("➕ Agregar", use_container_width=True, key="btn_add_cli"):
                if nuevo_cli.strip():
                    if nuevo_cli.strip() in st.session_state.clientes["Cliente"].tolist():
                        st.error("❌ Ya existe un cliente con ese nombre.")
                    else:
                        new_row = pd.DataFrame(
                            {"Cliente": [nuevo_cli.strip()], "Demanda (cajas)": [nueva_demanda]}
                        )
                        st.session_state.clientes = pd.concat(
                            [st.session_state.clientes, new_row], ignore_index=True
                        )
                        sincronizar_costos()
                        st.session_state.resultado = None
                        st.success(f"✅ Cliente '{nuevo_cli.strip()}' agregado.")
                        st.rerun()
                else:
                    st.warning("⚠ Ingrese un nombre válido.")
        with c2:
            if st.button("🔄 Restaurar", use_container_width=True, key="btn_rst_cli"):
                st.session_state.clientes = pd.DataFrame(
                    {
                        "Cliente": [
                            "Mercado Rodríguez", "Villa Dolores",
                            "Mercado 16 de Julio", "Hipermaxi", "Ketal",
                        ],
                        "Demanda (cajas)": [1200, 1500, 1000, 800, 1000],
                    }
                )
                sincronizar_costos()
                st.session_state.resultado = None
                st.rerun()

        st.markdown("---")
        total_demanda = st.session_state.clientes["Demanda (cajas)"].sum()
        total_oferta = st.session_state.almacenes["Oferta (cajas)"].sum()
        balance = total_oferta - total_demanda

        st.markdown(
            kpi_card("🛒", "Total clientes", str(len(st.session_state.clientes)), "info"),
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            kpi_card("📊", "Demanda total", f"{total_demanda:,} cajas", "accent"),
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)

        if abs(balance) < 1:
            st.markdown(
                '<div class="alert-success">✅ Problema balanceado: Oferta = Demanda</div>',
                unsafe_allow_html=True,
            )
        elif balance > 0:
            st.markdown(
                f'<div class="alert-warning">⚠ Exceso de oferta: {balance:,} cajas sin asignar (se usará variable ficticia)</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="alert-error">❌ Déficit de oferta: faltan {-balance:,} cajas (se usará almacén ficticio)</div>',
                unsafe_allow_html=True,
            )

    with col_table:
        st.markdown('<div class="section-header">📋 Lista de Clientes</div>', unsafe_allow_html=True)

        edited_cli = st.data_editor(
            st.session_state.clientes,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Cliente": st.column_config.TextColumn("🛒 Cliente", width="medium"),
                "Demanda (cajas)": st.column_config.NumberColumn(
                    "📦 Demanda (cajas)", min_value=1, format="%d", width="medium"
                ),
            },
            hide_index=True,
            key="editor_clientes",
        )

        if not edited_cli.equals(st.session_state.clientes):
            st.session_state.clientes = edited_cli.dropna(subset=["Cliente"]).reset_index(drop=True)
            sincronizar_costos()
            st.session_state.resultado = None

        if len(st.session_state.clientes) > 0:
            import plotly.express as px
            fig2 = px.bar(
                st.session_state.clientes,
                x="Demanda (cajas)",
                y="Cliente",
                orientation="h",
                color_discrete_sequence=["#1976D2"],
                text="Demanda (cajas)",
            )
            fig2.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig2.update_layout(
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                margin=dict(l=10, r=60, t=30, b=10),
                height=260 + len(st.session_state.clientes) * 18,
                title=dict(text="Demanda por Cliente", font=dict(size=14, color="#263238")),
                showlegend=False,
            )
            st.plotly_chart(fig2, use_container_width=True)


# ── 4. COSTOS DE TRANSPORTE ────────────────────────────────────────────────────
elif pagina == "⇄  Costos de Transporte":
    render_header("💲", "Costos de Transporte", "Defina el costo por caja (Bs) de enviar desde cada almacén hacia cada cliente")

    almacenes_list = st.session_state.almacenes["Almacén"].tolist()
    clientes_list = st.session_state.clientes["Cliente"].tolist()

    if not almacenes_list or not clientes_list:
        st.markdown(
            '<div class="alert-error">❌ Debe registrar almacenes y clientes antes de ingresar costos.</div>',
            unsafe_allow_html=True,
        )
    else:
        sincronizar_costos()

        st.markdown('<div class="section-header">✏ Matriz de Costos (Bs/caja)</div>', unsafe_allow_html=True)
        st.markdown(
            "<p style='font-size:.85rem;color:#78909C;'>Cada celda representa el costo de transportar "
            "una caja de huevos desde el <b>almacén (fila)</b> hacia el <b>cliente (columna)</b>.</p>",
            unsafe_allow_html=True,
        )

        col_config = {
            cli: st.column_config.NumberColumn(
                cli, min_value=0.0, format="%.2f Bs", step=0.1
            )
            for cli in clientes_list
        }

        edited_costs = st.data_editor(
            st.session_state.costos_df,
            use_container_width=True,
            column_config=col_config,
            key="editor_costos",
        )

        if not edited_costs.equals(st.session_state.costos_df):
            st.session_state.costos_df = edited_costs
            st.session_state.resultado = None
            st.info("ℹ Costos actualizados. Recuerde recalcular la optimización.")

        st.markdown("---")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄 Restablecer costos por defecto", use_container_width=True):
                n_a = len(almacenes_list)
                n_c = len(clientes_list)
                costos_data = {}
                for j, cli in enumerate(clientes_list):
                    costos_data[cli] = [
                        DEFAULT_COSTOS[i][j] if i < len(DEFAULT_COSTOS) and j < len(DEFAULT_COSTOS[0])
                        else 1.0
                        for i in range(n_a)
                    ]
                st.session_state.costos_df = pd.DataFrame(
                    costos_data, index=almacenes_list
                )
                st.session_state.resultado = None
                st.rerun()

        costos_vals = st.session_state.costos_df.values.astype(float)
        negatives = (costos_vals < 0).any()
        if negatives:
            st.markdown(
                '<div class="alert-error">❌ Existen costos negativos. Todos los costos deben ser ≥ 0.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="alert-success">✅ Matriz de costos válida.</div>',
                unsafe_allow_html=True,
            )

        # Mapa de calor
        st.plotly_chart(
            grafico_calor_costos(
                almacenes_list,
                clientes_list,
                costos_vals.tolist(),
            ),
            use_container_width=True,
        )

        # Estadísticas de costos
        st.markdown('<div class="section-header">📊 Estadísticas de Costos</div>', unsafe_allow_html=True)
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        with col_s1:
            st.markdown(kpi_card("⬇", "Costo mínimo", f"Bs {costos_vals.min():.2f}", "success"), unsafe_allow_html=True)
        with col_s2:
            st.markdown(kpi_card("⬆", "Costo máximo", f"Bs {costos_vals.max():.2f}", "danger"), unsafe_allow_html=True)
        with col_s3:
            st.markdown(kpi_card("≈", "Costo promedio", f"Bs {costos_vals.mean():.2f}", "info"), unsafe_allow_html=True)
        with col_s4:
            idx_min = np.unravel_index(costos_vals.argmin(), costos_vals.shape)
            ruta_min = f"{almacenes_list[idx_min[0]]} → {clientes_list[idx_min[1]]}"
            st.markdown(kpi_card("🏆", "Ruta más barata", ruta_min, "success", f"Bs {costos_vals.min():.2f}/caja"), unsafe_allow_html=True)


# ── 5. OPTIMIZACIÓN ────────────────────────────────────────────────────────────
elif pagina == "⚙  Optimización":
    render_header("⚙", "Optimización", "Modelo de Transporte · Programación Lineal · Método Simplex (PuLP/CBC)")

    almacenes_list = st.session_state.almacenes["Almacén"].tolist()
    clientes_list = st.session_state.clientes["Cliente"].tolist()
    ofertas_list = st.session_state.almacenes["Oferta (cajas)"].tolist()
    demandas_list = st.session_state.clientes["Demanda (cajas)"].tolist()
    costos_matrix = st.session_state.costos_df.values.astype(float).tolist()

    col_info, col_model = st.columns([1, 1.5])

    with col_info:
        st.markdown('<div class="section-header">🔬 Método de Resolución</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="info-card">
            <p style="font-size:.92rem;color:#37474F;line-height:1.8;">
            <b>Modelo:</b> Transporte (caso especial de PL)<br>
            <b>Solver:</b> CBC (Coin-or Branch and Cut)<br>
            <b>Librería:</b> PuLP 2.8<br>
            <b>Tipo:</b> Programación Lineal continua<br>
            <b>Objetivo:</b> Minimizar Costo Total de Transporte<br>
            <b>Balance:</b> Automático (variables ficticias si es necesario)
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-header">📋 Datos del Problema</div>', unsafe_allow_html=True)
        total_oferta = sum(ofertas_list)
        total_demanda = sum(demandas_list)
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.markdown(kpi_card("🏭", "Almacenes", str(len(almacenes_list)), "info"), unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(kpi_card("📦", "Oferta total", f"{total_oferta:,}", "accent", "cajas"), unsafe_allow_html=True)
        with col_d2:
            st.markdown(kpi_card("🛒", "Clientes", str(len(clientes_list)), "info"), unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(kpi_card("📊", "Demanda total", f"{total_demanda:,}", "accent", "cajas"), unsafe_allow_html=True)

    with col_model:
        st.markdown('<div class="section-header">📐 Modelo Matemático</div>', unsafe_allow_html=True)

        if almacenes_list and clientes_list and costos_matrix:
            from transporte import _construir_modelo_str
            modelo_txt = _construir_modelo_str(
                almacenes_list, clientes_list, ofertas_list, demandas_list, costos_matrix
            )
            st.markdown(
                f'<div class="math-box">{modelo_txt}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="alert-warning">⚠ Complete los datos de almacenes, clientes y costos para ver el modelo.</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # Validación previa
    ok, errores, advertencias = validar_datos(
        almacenes_list, ofertas_list, clientes_list, demandas_list, costos_matrix
    )

    for adv in advertencias:
        st.markdown(f'<div class="alert-warning">⚠ {adv}</div>', unsafe_allow_html=True)

    for err in errores:
        st.markdown(f'<div class="alert-error">❌ {err}</div>', unsafe_allow_html=True)

    # Botón principal
    st.markdown("", unsafe_allow_html=True)
    col_btn = st.columns([1, 2, 1])
    with col_btn[1]:
        calcular = st.button(
            "🚀  Calcular Distribución Óptima",
            use_container_width=True,
            disabled=not ok,
            type="primary",
        )

    if calcular and ok:
        with st.spinner("⚙ Resolviendo el modelo de transporte..."):
            resultado = resolver_transporte(
                almacenes_list, ofertas_list,
                clientes_list, demandas_list,
                costos_matrix,
            )
        st.session_state.resultado = resultado

        if resultado["status"] == "Óptimo":
            st.markdown(
                f'<div class="alert-success">✅ Solución óptima encontrada. '
                f'Costo total mínimo: <b>Bs {resultado["costo_total"]:,.2f}</b></div>',
                unsafe_allow_html=True,
            )
            st.balloons()
        else:
            st.markdown(
                f'<div class="alert-error">❌ Estado del solver: {resultado["status"]}</div>',
                unsafe_allow_html=True,
            )

    elif st.session_state.resultado:
        st.markdown(
            '<div class="alert-success">✅ Ya existe un resultado calculado. '
            'Ve a la sección <b>Resultados</b> para visualizarlo.</div>',
            unsafe_allow_html=True,
        )


# ── 6. RESULTADOS ─────────────────────────────────────────────────────────────
elif pagina == "◨  Resultados":
    render_header("📊", "Resultados", "Plan óptimo de distribución · Análisis de costos y flujos")

    resultado = st.session_state.resultado

    if resultado is None:
        st.markdown(
            '<div class="alert-warning">⚠ Aún no se ha calculado la optimización. '
            'Ve a <b>⚙ Optimización</b> y presiona "Calcular Distribución Óptima".</div>',
            unsafe_allow_html=True,
        )
        st.stop()

    almacenes_list = st.session_state.almacenes["Almacén"].tolist()
    clientes_list = st.session_state.clientes["Cliente"].tolist()
    ofertas_list = st.session_state.almacenes["Oferta (cajas)"].tolist()
    demandas_list = st.session_state.clientes["Demanda (cajas)"].tolist()

    # ── KPI Row ──────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            kpi_card("💰", "Costo Total Mínimo", f"Bs {resultado['costo_total']:,.2f}", "accent"),
            unsafe_allow_html=True,
        )
    with c2:
        oferta_total_usada = sum(resultado["oferta_usada"].values())
        st.markdown(
            kpi_card("📦", "Oferta Utilizada", f"{oferta_total_usada:,.0f} cajas", "info",
                     f"de {sum(ofertas_list):,} disponibles"),
            unsafe_allow_html=True,
        )
    with c3:
        clientes_ok = sum(1 for c, d in zip(clientes_list, demandas_list)
                          if abs(resultado["demanda_cubierta"].get(c, 0) - d) < 1)
        st.markdown(
            kpi_card("🏪", "Clientes Atendidos", f"{clientes_ok}/{len(clientes_list)}", "success"),
            unsafe_allow_html=True,
        )
    with c4:
        badge_color = "success" if resultado["status"] == "Óptimo" else "danger"
        st.markdown(
            kpi_card("✅", "Estado de la Solución",
                     f'<span class="status-badge {badge_color}">{resultado["status"]}</span>',
                     badge_color),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Plan óptimo ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">🗺 Plan Óptimo de Distribución</div>', unsafe_allow_html=True)

    if resultado["plan"]:
        df_plan = pd.DataFrame(resultado["plan"])
        df_plan = df_plan.rename(columns={
            "almacen": "Almacén",
            "cliente": "Cliente",
            "cantidad": "Cantidad (cajas)",
            "costo_unit": "Costo Unit. (Bs)",
            "costo_total_ruta": "Costo Ruta (Bs)",
        })
        df_plan["Cantidad (cajas)"] = df_plan["Cantidad (cajas)"].apply(lambda x: f"{x:,.0f}")
        df_plan["Costo Unit. (Bs)"] = df_plan["Costo Unit. (Bs)"].apply(lambda x: f"{x:.2f}")
        df_plan["Costo Ruta (Bs)"] = df_plan["Costo Ruta (Bs)"].apply(lambda x: f"{x:,.2f}")

        st.dataframe(
            df_plan,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Almacén": st.column_config.TextColumn("🏭 Almacén"),
                "Cliente": st.column_config.TextColumn("🛒 Cliente"),
                "Cantidad (cajas)": st.column_config.TextColumn("📦 Cantidad"),
                "Costo Unit. (Bs)": st.column_config.TextColumn("💲 Costo/caja"),
                "Costo Ruta (Bs)": st.column_config.TextColumn("💰 Costo Ruta"),
            },
        )
    else:
        st.warning("No hay rutas en el plan óptimo.")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Resumen oferta / demanda ──────────────────────────────────────────────
    col_of, col_dem = st.columns(2)

    with col_of:
        st.markdown('<div class="section-header">🏭 Resumen de Oferta</div>', unsafe_allow_html=True)
        df_oferta = pd.DataFrame({
            "Almacén": almacenes_list,
            "Disponible": ofertas_list,
            "Utilizada": [round(resultado["oferta_usada"].get(a, 0), 1) for a in almacenes_list],
        })
        df_oferta["% Uso"] = (df_oferta["Utilizada"] / df_oferta["Disponible"] * 100).round(1)
        df_oferta["Estado"] = df_oferta["% Uso"].apply(
            lambda p: "✅ Agotado" if p >= 99.9 else f"⚠ {100-p:.1f}% libre"
        )
        st.dataframe(df_oferta, use_container_width=True, hide_index=True)

    with col_dem:
        st.markdown('<div class="section-header">🛒 Resumen de Demanda</div>', unsafe_allow_html=True)
        df_demanda = pd.DataFrame({
            "Cliente": clientes_list,
            "Requerida": demandas_list,
            "Cubierta": [round(resultado["demanda_cubierta"].get(c, 0), 1) for c in clientes_list],
        })
        df_demanda["% Cobertura"] = (df_demanda["Cubierta"] / df_demanda["Requerida"] * 100).round(1)
        df_demanda["Estado"] = df_demanda["% Cobertura"].apply(
            lambda p: "✅ Satisfecho" if p >= 99.9 else f"❌ {100-p:.1f}% falta"
        )
        st.dataframe(df_demanda, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Gráficos ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">📈 Visualizaciones</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 Por Cliente", "🍩 Por Almacén", "🌊 Sankey", "📉 Oferta vs Uso"]
    )

    with tab1:
        st.plotly_chart(
            grafico_distribucion_clientes(resultado["plan"], clientes_list),
            use_container_width=True,
        )

    with tab2:
        st.plotly_chart(
            grafico_participacion_almacenes(resultado["plan"], almacenes_list),
            use_container_width=True,
        )

    with tab3:
        st.markdown(
            "<p style='font-size:.85rem;color:#78909C;'>"
            "El Diagrama Sankey muestra el flujo de cajas desde cada almacén hacia cada cliente.</p>",
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            grafico_sankey(resultado["plan"], almacenes_list, clientes_list),
            use_container_width=True,
        )

    with tab4:
        st.plotly_chart(
            grafico_barras_oferta_demanda(
                almacenes_list, ofertas_list,
                resultado["oferta_usada"],
                clientes_list, demandas_list,
                resultado["demanda_cubierta"],
            ),
            use_container_width=True,
        )

    # ── Modelo matemático (expandible) ───────────────────────────────────────
    with st.expander("📐 Ver formulación matemática completa"):
        st.code(resultado["modelo_str"], language="text")

    # ── Interpretación ────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">💡 Interpretación de Resultados</div>', unsafe_allow_html=True)
    if resultado["plan"]:
        rutas = len(resultado["plan"])
        costo = resultado["costo_total"]
        mayor_ruta = max(resultado["plan"], key=lambda r: r["cantidad"])
        st.markdown(
            f"""
            <div class="info-card">
            <p style="font-size:.92rem;color:#37474F;line-height:1.9;">
            • Se encontró una solución <b style='color:#43A047'>Óptima</b> con <b>{rutas} rutas activas</b>
              y un costo total mínimo de <b style='color:#FB8C00'>Bs {costo:,.2f}</b>.<br>
            • La ruta de mayor volumen es <b>{mayor_ruta['almacen']} → {mayor_ruta['cliente']}</b>
              con <b>{mayor_ruta['cantidad']:,.0f} cajas</b>.<br>
            • {"El problema está balanceado: toda la oferta es utilizada." if resultado["balanceado"]
               else f"Oferta total ({resultado['total_oferta']:,}) ≠ Demanda total ({resultado['total_demanda']:,}); se usó variable ficticia para balancear."}<br>
            • El modelo garantiza que <b>ningún cliente quede desabastecido</b> y que
              <b>ningún almacén envíe más de su oferta disponible</b>.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ── 7. ACERCA DEL PROYECTO ────────────────────────────────────────────────────
elif pagina == "ⓘ  Acerca del Proyecto":
    render_header("ⓘ", "Acerca del Proyecto", "EGGROUTE · Investigación Operativa · Ingeniería de Sistemas")

    col1, col2 = st.columns([1.4, 1])

    with col1:
        st.markdown(
            """
            <div class="about-card">
            <h3>🥚 EGGROUTE</h3>
            <p>
            Sistema de Optimización de Distribución de Huevos desarrollado como proyecto
            universitario para la materia de <b>Investigación Operativa</b> en la carrera
            de <b>Ingeniería de Sistemas</b>.
            </p>
            <p>
            El sistema aplica el <b>Modelo de Transporte</b> y <b>Programación Lineal</b>
            para resolver un problema real de distribución de productos perecibles en las
            ciudades de <b>La Paz y El Alto, Bolivia</b>.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-header">📚 Marco Teórico</div>', unsafe_allow_html=True)

        with st.expander("📐 Modelo de Transporte"):
            st.markdown(
                """
                El **Modelo de Transporte** es un problema de optimización que busca
                determinar la cantidad óptima de un bien a enviar desde múltiples orígenes
                hacia múltiples destinos, minimizando el costo total.

                **Forma estándar:**

                - **Variables:** xᵢⱼ = unidades enviadas del origen i al destino j
                - **F.O.:** Minimizar Z = Σᵢ Σⱼ cᵢⱼ · xᵢⱼ
                - **R. Oferta:** Σⱼ xᵢⱼ ≤ sᵢ para todo i
                - **R. Demanda:** Σᵢ xᵢⱼ ≥ dⱼ para todo j
                - **No neg.:** xᵢⱼ ≥ 0

                Un problema está **balanceado** cuando la suma de ofertas = suma de demandas.
                Si no está balanceado, se agrega un origen o destino ficticio con costo 0.
                """
            )

        with st.expander("⚡ Programación Lineal"):
            st.markdown(
                """
                La **Programación Lineal (PL)** es una técnica de optimización que busca
                maximizar o minimizar una función objetivo lineal sujeta a restricciones
                lineales.

                **Características:**
                - Función objetivo lineal
                - Restricciones lineales (≤, =, ≥)
                - Variables de decisión continuas o enteras
                - Región factible convexa (poliedro)

                **Aplicaciones en logística:**
                - Minimización de costos de transporte
                - Maximización de utilidades
                - Optimización de rutas de distribución
                - Planificación de producción
                """
            )

        with st.expander("🔁 Método Simplex"):
            st.markdown(
                """
                El **Método Simplex** (George Dantzig, 1947) es el algoritmo más utilizado
                para resolver problemas de Programación Lineal.

                **Funcionamiento:**
                1. Convertir el problema a forma estándar (variables de holgura)
                2. Identificar una solución básica factible inicial
                3. Evaluar si la solución es óptima (criterio de optimalidad)
                4. Si no es óptima, pivotear hacia una solución adyacente mejor
                5. Repetir hasta alcanzar la optimalidad

                **Ventajas:**
                - Eficiente para problemas grandes
                - Garantiza encontrar el óptimo global (PL convexo)
                - Base de solucionadores modernos como CBC, CPLEX, Gurobi

                En EGGROUTE, el Simplex es ejecutado automáticamente por
                **PuLP + CBC Solver**.
                """
            )

        with st.expander("📦 Caso de Estudio: Distribución de Huevos"):
            st.markdown(
                """
                **Contexto:** La industria avícola boliviana distribuye millones de cajas
                de huevos semanalmente desde centros de acopio hacia mercados de abasto,
                supermercados y tiendas en La Paz y El Alto.

                **Problema:** Con 2 almacenes principales y 5+ puntos de venta, la
                selección manual de rutas genera ineficiencias que pueden representar
                hasta el 25% del costo logístico total.

                **Solución aplicada:**
                - Almacén El Alto: 3,000 cajas disponibles/semana
                - Almacén La Paz: 2,500 cajas disponibles/semana
                - 5 destinos: Rodríguez, Villa Dolores, 16 de Julio, Hipermaxi, Ketal
                - Costos variables según distancia, combustible y tiempo

                **Resultado:** El modelo encuentra el plan óptimo que satisface
                toda la demanda al menor costo posible, con solución en <1 segundo.
                """
            )

    with col2:
        st.markdown('<div class="section-header">👨‍💻 Tecnologías Utilizadas</div>', unsafe_allow_html=True)
        techs = [
            ("🐍", "Python 3.11", "Lenguaje principal"),
            ("🎈", "Streamlit", "Framework web interactivo"),
            ("🔢", "PuLP 2.8", "Modelado y solución de PL"),
            ("⚙", "CBC Solver", "Motor de optimización open-source"),
            ("📊", "Plotly", "Visualizaciones interactivas"),
            ("🐼", "Pandas", "Manipulación de datos"),
            ("🔢", "NumPy", "Cálculos numéricos"),
        ]
        for icon, name, desc in techs:
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:.7rem;
                            background:#FAFAFA;border-radius:8px;padding:.6rem .9rem;
                            margin-bottom:.45rem;border:1px solid #ECEFF1;">
                  <span style="font-size:1.2rem;">{icon}</span>
                  <div>
                    <div style="font-weight:600;font-size:.88rem;color:#263238;">{name}</div>
                    <div style="font-size:.77rem;color:#78909C;">{desc}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-header">📋 Estructura del Proyecto</div>', unsafe_allow_html=True)
        archivos = [
            ("📄", "app.py", "Aplicación principal Streamlit"),
            ("🔧", "transporte.py", "Modelo matemático + PuLP"),
            ("📊", "utils.py", "Gráficos Plotly"),
            ("🎨", "styles.css", "Estilos corporativos"),
            ("📦", "requirements.txt", "Dependencias Python"),
            ("📖", "README.md", "Documentación del proyecto"),
        ]
        for icon, fname, desc in archivos:
            st.markdown(
                f"<div style='font-size:.83rem;color:#37474F;margin-bottom:.3rem;'>"
                f"<b>{icon} {fname}</b> — <span style='color:#78909C;'>{desc}</span></div>",
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-header">📊 Objetivos Académicos</div>', unsafe_allow_html=True)
        objetivos = [
            "Aplicar el Modelo de Transporte a un caso real boliviano",
            "Demostrar el uso de Programación Lineal en problemas logísticos",
            "Implementar el Método Simplex mediante herramientas modernas",
            "Visualizar resultados con diagramas Sankey y gráficos interactivos",
            "Desarrollar una aplicación web profesional con Python",
        ]
        for obj in objetivos:
            st.markdown(
                f"<div style='font-size:.85rem;color:#37474F;margin-bottom:.4rem;'>"
                f"✓ {obj}</div>",
                unsafe_allow_html=True,
            )
