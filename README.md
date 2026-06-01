# 🥚 EGGROUTE — Sistema de Optimización de Distribución de Huevos

> Proyecto Universitario · Investigación Operativa · Ingeniería de Sistemas

---

## 📋 Descripción

EGGROUTE es una aplicación web desarrollada en Python con Streamlit que aplica el
**Modelo de Transporte** y **Programación Lineal** para optimizar la distribución de
cajas de huevos entre almacenes y clientes en las ciudades de **La Paz y El Alto, Bolivia**.

El sistema determina el plan de distribución de **mínimo costo total**, satisfaciendo
toda la demanda de los clientes sin exceder la oferta de los almacenes.

---

## 🎯 Objetivos

- Aplicar el Modelo de Transporte a un caso de distribución real
- Resolver el problema mediante Programación Lineal (PuLP / Simplex)
- Visualizar el flujo óptimo con diagramas Sankey interactivos
- Demostrar la aplicación de Investigación Operativa en logística

---

## 🚀 Instalación y Ejecución

### Requisitos

- Python 3.9+
- pip

### Pasos

```bash
# 1. Clonar o descomprimir el proyecto
cd eggroute

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar la aplicación
streamlit run app.py
```

La aplicación se abrirá automáticamente en `http://localhost:8501`

---

## 📁 Estructura del Proyecto

```
eggroute/
├── app.py              # Aplicación principal Streamlit
├── transporte.py       # Modelo matemático + solver PuLP
├── utils.py            # Gráficos interactivos con Plotly
├── styles.css          # Estilos corporativos (dashboard logístico)
├── requirements.txt    # Dependencias Python
└── README.md           # Este archivo
```

---

## 📐 Modelo Matemático

### Variables de Decisión
```
xᵢⱼ = Cantidad de cajas enviadas del Almacén i al Cliente j
```

### Función Objetivo
```
Minimizar Z = Σᵢ Σⱼ cᵢⱼ · xᵢⱼ
```

### Restricciones
```
Oferta:   Σⱼ xᵢⱼ ≤ sᵢ   ∀i   (no superar oferta del almacén i)
Demanda:  Σᵢ xᵢⱼ ≥ dⱼ   ∀j   (satisfacer demanda del cliente j)
No neg.:  xᵢⱼ ≥ 0        ∀i,j
```

---

## 📊 Caso de Estudio (Datos de Ejemplo)

| Almacén   | Oferta (cajas) |
|-----------|---------------|
| El Alto   | 3,000         |
| La Paz    | 2,500         |

| Cliente              | Demanda (cajas) |
|---------------------|----------------|
| Mercado Rodríguez   | 1,200          |
| Villa Dolores       | 1,500          |
| Mercado 16 de Julio | 1,000          |
| Hipermaxi           | 800            |
| Ketal               | 1,000          |

### Matriz de Costos (Bs/caja)

|            | Rodríguez | V. Dolores | 16 Julio | Hipermaxi | Ketal |
|------------|-----------|------------|----------|-----------|-------|
| El Alto    | 1.50      | 1.00       | 0.50     | 2.00      | 1.80  |
| La Paz     | 0.80      | 1.80       | 2.50     | 1.00      | 1.20  |

---

## 🔧 Tecnologías

| Tecnología   | Versión | Uso                        |
|--------------|---------|----------------------------|
| Python       | 3.11    | Lenguaje principal         |
| Streamlit    | 1.35    | Interfaz web               |
| PuLP         | 2.8     | Modelado PL + CBC Solver   |
| Plotly       | 5.22    | Visualizaciones            |
| Pandas       | 2.2     | Manipulación de datos      |
| NumPy        | 1.26    | Cálculos numéricos         |

---

## 📚 Referencias

- Hillier, F. & Lieberman, G. (2010). *Introducción a la Investigación de Operaciones*. McGraw-Hill.
- Taha, H. (2012). *Investigación de Operaciones*. Pearson.
- Mitchell, S. et al. (2011). *PuLP: A Linear Programming Toolkit for Python*.

---

*Desarrollado para la materia de Investigación Operativa · Ingeniería de Sistemas · Bolivia*
