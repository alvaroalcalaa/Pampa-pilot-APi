# ==========================================================
# productivity_index.py
# MVP - Índice de Productividad Agro (0 a 100)
#
# INPUTS del usuario:
# - provincia (dropdown)
# - departamento (dropdown)
# - cultivo (dropdown)
# - mes siembra (dropdown)
# - superficie_ha (número)
#
# OUTPUT:
# - productivity_index (0-100)
# - explicación de factores que suman/restan
#
# Ejecutar:
# python productivity_index.py
# ==========================================================

import pandas as pd


# ==========================================================
# 1. DATASET MOCK
# Para MVP, datos simulados. En producción, se reemplazaría por consulta a base de datos.
# Para esto hay que importar sqlite3 o similar y hacer la consulta a la tabla correspondiente.
# Ejemplo de query para tener el promedio de productividad histórica por zona y cultivo:
#     query = """
#    SELECT AVG(pa.rendimiento_kg_ha)
#    FROM produccion_agricola pa
#    JOIN departamentos d
#        ON pa.departamento_id = d.id
#    JOIN provincias p
#        ON d.provincia_id = p.id
#    JOIN cultivos c
#        ON pa.cultivo_id = c.id
#    WHERE p.provincia = ?
#      AND d.departamento = ?
#      AND c.cultivo = ?;
#    """
# ==========================================================

def load_mock_data():

    data = [
        {
            "provincia": "Buenos Aires",
            "departamento": "Pergamino",
            "cultivo": "Maiz",
            "historical_yield": 92,
            "risk_score": 18,
            "recommended_max_ha": 25000,
            "ideal_months": [9, 10, 11]
        },
        {
            "provincia": "Buenos Aires",
            "departamento": "Pergamino",
            "cultivo": "Soja",
            "historical_yield": 88,
            "risk_score": 20,
            "recommended_max_ha": 26000,
            "ideal_months": [10, 11, 12]
        },
        {
            "provincia": "Cordoba",
            "departamento": "Marcos Juarez",
            "cultivo": "Maiz",
            "historical_yield": 95,
            "risk_score": 14,
            "recommended_max_ha": 30000,
            "ideal_months": [9, 10, 11]
        },
        {
            "provincia": "Santa Fe",
            "departamento": "General Lopez",
            "cultivo": "Soja",
            "historical_yield": 90,
            "risk_score": 17,
            "recommended_max_ha": 22000,
            "ideal_months": [10, 11, 12]
        },
        {
            "provincia": "Chaco",
            "departamento": "Comandante Fernandez",
            "cultivo": "Algodon",
            "historical_yield": 62,
            "risk_score": 58,
            "recommended_max_ha": 18000,
            "ideal_months": [11, 12, 1]
        }
    ]

    return pd.DataFrame(data)


# ==========================================================
# 2. OPCIONES PARA FRONT
# ==========================================================

def available_months():
    """
    Dropdown meses.
    """
    return {
        1: "Enero",
        2: "Febrero",
        3: "Marzo",
        4: "Abril",
        5: "Mayo",
        6: "Junio",
        7: "Julio",
        8: "Agosto",
        9: "Septiembre",
        10: "Octubre",
        11: "Noviembre",
        12: "Diciembre"
    }


# ==========================================================
# 3. BUSCAR REGISTRO
# ==========================================================

def get_zone_crop_data(df, provincia, departamento, cultivo):

    row = df[
        (df["provincia"] == provincia) &
        (df["departamento"] == departamento) &
        (df["cultivo"] == cultivo)
    ]

    if row.empty:
        return None

    return row.iloc[0]


# ==========================================================
# 4. SCORE POR MES
# ==========================================================

def month_fit_score(month, ideal_months):
    """
    Evalúa compatibilidad del mes elegido.

    Ideal exacto = 95
    Mes vecino = 75
    Cercano = 55
    Malo = 30
    """

    if month in ideal_months:
        return 95

    # vecinos inmediatos
    for m in ideal_months:
        if abs(month - m) == 1:
            return 75

    # cercanos
    for m in ideal_months:
        if abs(month - m) == 2:
            return 55

    return 30


# ==========================================================
# 5. CALCULO DEL INDICE
# ==========================================================

def calculate_productivity_index(
    historical_yield,
    risk_score,
    month_score,
    surface_ha,
    recommended_max_ha
):

    details = []
    score = 0

    # rendimiento histórico
    yield_points = historical_yield * 0.40
    score += yield_points
    details.append(
        f"+{yield_points:.1f} rendimiento histórico"
    )

    # mes de siembra correcto
    season_points = month_score * 0.35
    score += season_points
    details.append(
        f"+{season_points:.1f} compatibilidad época de siembra"
    )

    # riesgo
    risk_penalty = risk_score * 0.20
    score -= risk_penalty
    details.append(
        f"-{risk_penalty:.1f} riesgo climático"
    )

    # tamaño superficie
    if surface_ha > recommended_max_ha:

        extra_ratio = surface_ha / recommended_max_ha
        size_penalty = min((extra_ratio - 1) * 20, 15)

        score -= size_penalty

        details.append(
            f"-{size_penalty:.1f} superficie mayor a recomendada"
        )

    else:
        score += 5
        details.append("+5.0 escala operativa eficiente")

    score = max(0, min(100, score))

    return round(score, 2), details


# ==========================================================
# 6. FUNCION PRINCIPAL
# ==========================================================

def productivity_index(
    provincia,
    departamento,
    cultivo,
    mes_siembra,
    superficie_ha
):

    df = load_mock_data()

    data = get_zone_crop_data(
        df,
        provincia,
        departamento,
        cultivo
    )

    if data is None:
        return {
            "error": "Combinación no encontrada."
        }

    # score del mes elegido
    month_score = month_fit_score(
        mes_siembra,
        data["ideal_months"]
    )

    score, details = calculate_productivity_index(
        historical_yield=data["historical_yield"],
        risk_score=data["risk_score"],
        month_score=month_score,
        surface_ha=superficie_ha,
        recommended_max_ha=data["recommended_max_ha"]
    )

    return {
        "provincia": provincia,
        "departamento": departamento,
        "cultivo": cultivo,
        "mes_siembra": available_months()[mes_siembra],
        "superficie_ha": superficie_ha,
        "productivity_index": score,
        "explanation": details
    }


# ==========================================================
# 7. TEST
# ==========================================================

if __name__ == "__main__":

    result = productivity_index(
        provincia="Buenos Aires",
        departamento="Pergamino",
        cultivo="Maiz",
        mes_siembra=10,
        superficie_ha=12000
    )

    print(result)