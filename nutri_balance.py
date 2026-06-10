# ==========================================================
# nutri_balance.py
# MVP LOCAL - Nutri Balance
#
# Dos modos:
# 1) Por Cultivo
# 2) Mi Balance
#
# Ejecutar:
# python nutri_balance.py
# ==========================================================

import pandas as pd


# ==========================================================
# MOCK DATABASE
# ==========================================================
# Valores ideales simplificados por cultivo
# Escala inventada para demo

def load_crop_profiles():
    """
    Nutrientes ideales por cultivo.
    """

    data = [
        {
            "cultivo": "Maiz",
            "N": 80,
            "P": 65,
            "K": 60,
            "pH_min": 6.0,
            "pH_max": 7.2,
            "MO": 3.0
        },
        {
            "cultivo": "Soja",
            "N": 45,
            "P": 70,
            "K": 58,
            "pH_min": 6.0,
            "pH_max": 7.0,
            "MO": 2.8
        },
        {
            "cultivo": "Trigo",
            "N": 72,
            "P": 62,
            "K": 55,
            "pH_min": 6.0,
            "pH_max": 7.3,
            "MO": 3.1
        },
        {
            "cultivo": "Girasol",
            "N": 58,
            "P": 55,
            "K": 62,
            "pH_min": 6.2,
            "pH_max": 7.5,
            "MO": 2.6
        }
    ]

    return pd.DataFrame(data)


# ==========================================================
# TAB 1 - POR CULTIVO
# Input recibido: tipo de cultivo
# Output: perfil ideal de balance nutricional del suelo + tips
# ==========================================================

def crop_profile(cultivo):
    """
    Devuelve perfil ideal.
    """

    df = load_crop_profiles()

    row = df[df["cultivo"] == cultivo]

    if row.empty:
        return {"error": "Cultivo no encontrado"}

    row = row.iloc[0]

    return {
        "cultivo": cultivo,
        "ideal_values": {
            "Nitrogeno_N": row["N"],
            "Fosforo_P": row["P"],
            "Potasio_K": row["K"],
            "pH": f'{row["pH_min"]} - {row["pH_max"]}',
            "Materia_Organica": row["MO"]
        },
        "tips": [
            "Monitorear análisis de suelo antes de sembrar",
            "Ajustar fertilización según rendimiento objetivo",
            "Controlar pH y materia orgánica"
        ]
    }


# ==========================================================
# HELPERS SCORE
# Transformación de valores reales en puntos númericos del balance nutricional
# ==========================================================

def nutrient_points(actual, ideal):
    """
    Puntaje según cercanía al ideal.
    """

    ratio = actual / ideal

    if ratio >= 1:
        return 25

    elif ratio >= 0.85:
        return 20

    elif ratio >= 0.70:
        return 15

    elif ratio >= 0.50:
        return 10

    return 5


def ph_points(actual_ph, ph_min, ph_max):

    if ph_min <= actual_ph <= ph_max:
        return 15

    elif abs(actual_ph - ph_min) <= 0.4:
        return 10

    elif abs(actual_ph - ph_max) <= 0.4:
        return 10

    return 5


def mo_points(actual, ideal):

    if actual >= ideal:
        return 10

    elif actual >= ideal * 0.8:
        return 7

    elif actual >= ideal * 0.6:
        return 5

    return 2


# ==========================================================
# TAB 2 - MI BALANCE
# Input recibido: cultivo + valores reales nutricionales de N, P, K, pH, MO
# Output: score 0-100 (con helpers) + detalles de cada nutriente + recomendaciones
# Acceso directo a la IA con los datos del balance nutricional (a desarrollar en futuro)
# ==========================================================

def my_balance(
    cultivo,
    N,
    P,
    K,
    ph,
    materia_organica
):
    """
    Evalúa balance nutricional.
    Score 0-100
    """

    df = load_crop_profiles()

    row = df[df["cultivo"] == cultivo]

    if row.empty:
        return {"error": "Cultivo no encontrado"}

    row = row.iloc[0]

    score = 0
    details = []
    recommendations = []

    # -----------------------------------
    # N
    # -----------------------------------
    pts = nutrient_points(N, row["N"])
    score += pts

    if N < row["N"]:
        details.append("- Nitrógeno bajo")
        recommendations.append(
            "Evaluar fertilización nitrogenada"
        )
    else:
        details.append("+ Nitrógeno adecuado")

    # -----------------------------------
    # P
    # -----------------------------------
    pts = nutrient_points(P, row["P"])
    score += pts

    if P < row["P"]:
        details.append("- Fósforo bajo")
        recommendations.append(
            "Considerar MAP / fosfatados"
        )
    else:
        details.append("+ Fósforo adecuado")

    # -----------------------------------
    # K
    # -----------------------------------
    pts = nutrient_points(K, row["K"])
    score += pts

    if K < row["K"]:
        details.append("- Potasio bajo")
        recommendations.append(
            "Analizar reposición potásica"
        )
    else:
        details.append("+ Potasio adecuado")

    # -----------------------------------
    # pH
    # -----------------------------------
    pts = ph_points(
        ph,
        row["pH_min"],
        row["pH_max"]
    )
    score += pts

    if ph < row["pH_min"]:
        details.append("- pH ácido")
        recommendations.append(
            "Evaluar encalado"
        )

    elif ph > row["pH_max"]:
        details.append("- pH elevado")
        recommendations.append(
            "Revisar disponibilidad de micronutrientes"
        )
    else:
        details.append("+ pH correcto")

    # -----------------------------------
    # MO
    # -----------------------------------
    pts = mo_points(
        materia_organica,
        row["MO"]
    )
    score += pts

    if materia_organica < row["MO"]:
        details.append("- Materia orgánica baja")
        recommendations.append(
            "Incorporar coberturas / rotación"
        )
    else:
        details.append("+ Materia orgánica saludable")

    score = round(min(score, 100), 2)

    return {
        "cultivo": cultivo,
        "nutri_balance_score": score,
        "details": details,
        "recommendations": recommendations,
        "ai_button_prompt":
            "Analizar con IA este balance nutricional"
    }


# ==========================================================
# TEST LOCAL
# ==========================================================

if __name__ == "__main__":

    print("\n=========== TAB 1 ===========")
    print(crop_profile("Maiz"))

    print("\n=========== TAB 2 ===========")
    print(
        my_balance(
            cultivo="Maiz",
            N=52,
            P=40,
            K=61,
            ph=5.8,
            materia_organica=2.1
        )
    )