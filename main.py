# -*- coding: utf-8 -*-
"""
Flet-приложение: Калькулятор зубчатых передач по ГОСТ 13678-73.
Запуск: flet run main.py
Сборка APK: flet build apk
"""

import math
import base64
import flet as ft

# ============================================================
# 1. ТАБЛИЦЫ ГОСТ 13678-73
# ============================================================

MODULES_ROW1 = [
    0.05, 0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095,
    0.1, 0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.2,
    0.22, 0.25, 0.28, 0.3, 0.34, 0.36, 0.4, 0.45, 0.5,
    0.55, 0.6, 0.7, 0.8, 0.9, 1.0
]
MODULES_ROW2 = [
    0.0525, 0.0575, 0.0625, 0.0675, 0.0725, 0.0775, 0.0825, 0.0875,
    0.0925, 0.0975, 0.105, 0.115, 0.125, 0.135, 0.145, 0.155,
    0.165, 0.175, 0.19, 0.21, 0.24, 0.26, 0.32, 0.38, 0.42
]

TABLE3_S_STAR = {
    "type1": [{"z_max": 10, "s": 0.33}, {"z_max": 20, "s": 0.40}, {"z_max": 100, "s": 0.50}],
    "type2": [{"z_max": 10, "s": 0.40}, {"z_max": 20, "s": 0.42}, {"z_max": 100, "s": 0.50}],
}

TABLE4_RHO_A_STAR = {
    6: (0.35, 0.40), 7: (0.30, 0.30),
    8: (0.25, 0.30), 9: (0.25, 0.30), 10: (0.25, 0.30),
    11: (0.25, 0.30), 12: (0.30, 0.30),
}
DEFAULT_RHO_A_STAR = 0.30

TABLE5_HF_STAR = {
    8: {"type2": 1.49, "type1_wheel": None},
    9: {"type2": 1.60, "type1_wheel": None},
}
DEFAULT_HF_TYPE2 = 1.70
DEFAULT_HF_TYPE1_WHEEL = 1.57

TABLE6_TYPE1_SHEAR = {
    6:  {"d": 6.0, "da": 7.3436, "df": 2.92, "st": 0.70, "sw": 0.755},
    7:  {"d": 7.0, "da": 8.3454, "df": 3.87, "st": 0.70, "sw": 0.784},
    8:  {"d": 8.0, "da": 9.3464, "df": 4.44, "st": 0.70, "sw": 0.773},
    9:  {"d": 9.0, "da": 10.3482, "df": 5.32, "st": 0.70, "sw": 0.781},
    10: {"d": 10.0, "da": 11.3480, "df": 6.29, "st": 0.70, "sw": 0.821},
    11: {"d": 11.0, "da": 12.6024, "df": 7.20, "st": 0.83, "sw": 0.728},
    12: {"d": 12.0, "da": 13.6052, "df": 8.40, "st": 0.83, "sw": 0.776},
    14: {"d": 14.0, "da": 15.6044, "df": 9.84, "st": 0.83, "sw": 0.762},
    15: {"d": 15.0, "da": 16.6048, "df": 10.63, "st": 0.83, "sw": 0.760},
    16: {"d": 16.0, "da": 17.6060, "df": 11.66, "st": 0.83, "sw": 0.775},
    18: {"d": 18.0, "da": 19.6056, "df": 13.58, "st": 0.83, "sw": 0.779},
    20: {"d": 20.0, "da": 21.6062, "df": 15.32, "st": 0.83, "sw": 0.794},
}

TABLE7_TYPE1_FULL = {
    6:  {"delta_c": [0.29, 0.30, 0.31], "rho": [1.90, 1.95, 2.00]},
    7:  {"delta_c": [0.20, 0.22, 0.25], "rho": [2.00, 2.05, 2.10]},
    8:  {"delta_c": [0.18, 0.20, 0.22], "rho": [2.10, 2.15, 2.20]},
    9:  {"delta_c": [0.20, 0.21, 0.22], "rho": [2.15, 2.20, 2.25]},
    10: {"delta_c": [0.20, 0.21, 0.22], "rho": [2.25, 2.30, 2.35]},
    11: {"delta_c": [0.20, 0.21, 0.22], "rho": [2.35, 2.40, 2.45]},
    12: {"delta_c": [0.18, 0.19, 0.20], "rho": [2.45, 2.50, 2.55]},
    14: {"delta_c": [0.16, 0.17, 0.18], "rho": [2.55, 2.60, 2.65]},
    15: {"delta_c": [0.15, 0.16, 0.17], "rho": [2.60, 2.65, 2.70]},
    16: {"delta_c": [0.14, 0.15, 0.16], "rho": [2.70, 2.75, 2.80]},
    18: {"delta_c": [0.12, 0.13, 0.14], "rho": [2.80, 2.85, 2.90]},
    20: {"delta_c": [0.12, 0.13, 0.14], "rho": [2.90, 2.95, 3.00]},
}

TABLE8_TYPE2 = [
    {"z_min": 8,  "z_max": 12,  "rho": 1.90, "delta_c": 0.16},
    {"z_min": 13, "z_max": 20,  "rho": 1.95, "delta_c": 0.18},
    {"z_min": 21, "z_max": 50,  "rho": 2.00, "delta_c": 0.21},
    {"z_min": 51, "z_max": 100, "rho": 2.10, "delta_c": 0.24},
]

TABLE9_FA = {
    2: {3: 7, 6: 8, 10: 10, 18: 12, 30: 14, 50: 17, 70: 20, 999: 24},
    3: {3: 10, 6: 12, 10: 14, 18: 17, 30: 20, 50: 24, 70: 28, 999: 35},
    4: {3: 14, 6: 17, 10: 20, 18: 24, 30: 28, 50: 35, 70: 42, 999: 50},
    5: {3: 20, 6: 24, 10: 28, 18: 35, 30: 42, 50: 50, 70: 60, 999: 72},
    6: {3: 28, 6: 35, 10: 42, 18: 50, 30: 60, 50: 72, 70: 85, 999: 100},
}

TABLE10_FP = {2: 4, 3: 5, 4: 6, 5: 7, 6: 9}

TABLE11_FDA1 = {
    2: {0.1: 7, 0.2: 10, 0.4: 15, 0.6: 20, 1.0: 30},
    3: {0.1: 10, 0.2: 15, 0.4: 20, 0.6: 30, 1.0: 40},
    4: {0.1: 15, 0.2: 20, 0.4: 30, 0.6: 40, 1.0: 60},
    5: {0.2: 40, 0.4: 60, 0.6: 80, 1.0: 100},
    6: {0.2: 50, 0.4: 80, 0.6: 120},
}

TABLE12_FDA2 = {
    2: {
        (0.05, 0.1):   {5: 8,  30: 10},
        (0.1, 0.15):   {5: 10, 30: 12},
        (0.15, 0.3):   {5: 12, 30: 15, 999: 20},
        (0.3, 0.6):    {5: 17, 30: 25},
        (0.6, 1.0):    {5: 20, 30: 35},
    },
    3: {
        (0.05, 0.1):   {5: 10, 30: 12},
        (0.1, 0.15):   {5: 12, 30: 15},
        (0.15, 0.3):   {5: 15, 30: 17, 999: 25},
        (0.3, 0.6):    {5: 20, 30: 30},
        (0.6, 1.0):    {5: 25, 30: 40},
    },
    4: {
        (0.05, 0.1):   {5: 15, 30: 20},
        (0.1, 0.15):   {5: 20, 30: 25},
        (0.15, 0.3):   {5: 25, 30: 30},
        (0.3, 0.6):    {5: 40, 30: 50},
        (0.6, 1.0):    {5: 50, 30: 65},
    },
    5: {
        (0.05, 0.1):   {5: 25, 30: 30},
        (0.1, 0.15):   {5: 30, 30: 35},
        (0.15, 0.3):   {5: 35, 30: 45},
        (0.3, 0.6):    {5: 55, 30: 55},
        (0.6, 1.0):    {5: 70, 30: 85},
    },
    6: {
        (0.3, 0.6):    {5: 90, 30: 90},
        (0.6, 1.0):    {5: 100, 30: 120},
    },
}

TABLE13_DA = {
    2: {"wheel": {0.1: 10, 0.15: 12, 0.3: 17, 0.6: 20, 1.0: 24}, "trib": {0.1: 12, 0.15: 15}},
    3: {"wheel": {0.1: 12, 0.15: 15, 0.3: 20, 0.6: 24, 1.0: 30}, "trib": {0.1: 14, 0.15: 18}},
    4: {"wheel": {0.1: 15, 0.15: 20, 0.3: 28, 0.6: 35, 1.0: 45}, "trib": {0.1: 18, 0.15: 22}},
    5: {"wheel": {0.1: 20, 0.15: 25, 0.3: 40, 0.6: 50, 1.0: 60}, "trib": {0.1: 22, 0.15: 28}},
    6: {"wheel": {0.3: 60, 0.6: 75}, "trib": {}},
}

TABLE14_DF = {
    2: {"wheel": {0.1: 14, 0.15: 18, 0.3: 25, 0.6: 30, 1.0: 35}, "trib": {0.1: 16, 0.15: 20}},
    3: {"wheel": {0.1: 22, 0.15: 28, 0.3: 35, 0.6: 45, 1.0: 55}, "trib": {0.1: 25, 0.15: 30}},
    4: {"wheel": {0.1: 30, 0.15: 35, 0.3: 50, 0.6: 60, 1.0: 75}, "trib": {0.1: 35, 0.15: 40}},
    5: {"wheel": {0.1: 35, 0.15: 45, 0.3: 55, 0.6: 75, 1.0: 100}, "trib": {}},
    6: {"wheel": {0.3: 100, 0.6: 120}, "trib": {}},
}

TABLE15_ST = {
    2: {0.1: 10, 0.15: 12, 0.3: 20, 0.6: 30, 1.0: 35},
    3: {0.1: 25, 0.15: 30, 0.3: 35, 0.6: 45, 1.0: 55},
    4: {0.1: 20, 0.15: 25, 0.3: 35, 0.6: 45, 1.0: 60},
    5: {0.1: 35, 0.15: 45, 0.3: 60, 0.6: 80, 1.0: 100},
    6: {0.3: 120, 0.6: 150},
}

TABLE16_FFR = {
    2: {0.1: 2, 0.15: 3, 0.3: 4, 0.6: 6, 1.0: 8},
    3: {0.1: 3, 0.15: 4, 0.3: 6, 0.6: 8, 1.0: 11},
    4: {0.1: 4, 0.15: 6, 0.3: 8, 0.6: 11, 1.0: 14},
    5: {0.1: 5, 0.15: 7, 0.3: 10, 0.6: 14, 1.0: 18},
    6: {0.3: 18, 0.6: 24},
}


# ============================================================
# 2. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def lookup_range(table, key, subkey=None):
    if subkey is not None:
        sub = table.get(key, {})
        if not sub:
            return None
        if subkey in sub:
            return sub[subkey]
        for upper in sorted(sub):
            if subkey <= upper:
                return sub[upper]
        return list(sub.values())[-1]
    return table.get(key)


def get_s_star(z, gear_type):
    rows = TABLE3_S_STAR["type1"] if gear_type == 1 else TABLE3_S_STAR["type2"]
    for row in rows:
        if z <= row["z_max"]:
            return row["s"]
    return 0.50


def get_rho_a_star(z_shear, gear_type):
    if gear_type == 1:
        return DEFAULT_RHO_A_STAR
    val = TABLE4_RHO_A_STAR.get(z_shear)
    if isinstance(val, tuple):
        return val[1] if val[1] is not None else val[0]
    return val if val is not None else DEFAULT_RHO_A_STAR


def get_hf_star(z, gear_type, is_wheel=True):
    if gear_type == 2:
        return TABLE5_HF_STAR.get(z, {}).get("type2", DEFAULT_HF_TYPE2)
    if is_wheel:
        val = TABLE5_HF_STAR.get(z, {}).get("type1_wheel")
        return val if val is not None else DEFAULT_HF_TYPE1_WHEEL
    return None


def get_rho_delta_c_type2(z):
    for row in TABLE8_TYPE2:
        if row["z_min"] <= z <= row["z_max"]:
            return row["rho"], row["delta_c"]
    last = TABLE8_TYPE2[-1]
    return last["rho"], last["delta_c"]


def get_rho_delta_c_type1_wheel(z_shear, z_wheel):
    row = TABLE7_TYPE1_FULL.get(z_shear)
    if row is None:
        available = sorted(TABLE7_TYPE1_FULL.keys())
        closest = max([k for k in available if k <= z_shear], default=available[0])
        row = TABLE7_TYPE1_FULL[closest]
    if z_wheel <= 40:
        idx = 0
    elif z_wheel <= 70:
        idx = 1
    else:
        idx = 2
    return row["rho"][idx], row["delta_c"][idx]


def lookup_fda2(degree, m, da):
    module_ranges = TABLE12_FDA2.get(degree, {})
    for (m_min, m_max), da_map in module_ranges.items():
        if m_min <= m <= m_max:
            if da <= 5:
                return da_map.get(5)
            elif da <= 30:
                return da_map.get(30)
            else:
                return da_map.get(999, da_map.get(30))
    return None


# ============================================================
# 3. ГЕОМЕТРИЯ И ДОПУСКИ
# ============================================================

def calc_geometry(z1, z2, m, gear_type):
    d1 = m * z1
    d2 = m * z2
    a = (d1 + d2) / 2
    pt = math.pi * m
    tau1_deg = 360 / z1

    hf1_star = None
    rho1_star = None
    delta_c1_star = None
    rho_a1_star = None
    s1_star = None
    delta1_deg = None
    sw1 = None

    if gear_type == 1 and z1 in TABLE6_TYPE1_SHEAR:
        row = TABLE6_TYPE1_SHEAR[z1]
        da1 = row["da"] * m
        df1 = row["df"] * m
        st1 = row["st"] * m
        sw1 = row["sw"] * m
        rho_a1_star = get_rho_a_star(z1, gear_type)
    elif gear_type == 2:
        hf1_star = get_hf_star(z1, gear_type, is_wheel=False) or DEFAULT_HF_TYPE2
        rho1_star, delta_c1_star = get_rho_delta_c_type2(z1)
        rho_a1_star = get_rho_a_star(z1, gear_type)
        df1 = d1 - 2 * hf1_star * m
        s1_star = get_s_star(z1, gear_type)
        st1 = s1_star * pt
        delta1_rad = st1 / d1
        delta1_deg = math.degrees(delta1_rad)
        Dc1 = d1 - 2 * delta_c1_star * m
        da1 = d1 + 2 * m * (1 + delta_c1_star - rho_a1_star * (1 - math.cos(delta1_rad)))
        rho1 = rho1_star * m
        sw1 = 2 * rho1 - Dc1 * math.sin(delta1_rad)
    else:
        hf1_star = DEFAULT_HF_TYPE1_WHEEL
        df1 = d1 - 2 * hf1_star * m
        s1_star = get_s_star(z1, gear_type)
        st1 = s1_star * pt
        delta1_rad = st1 / d1
        delta1_deg = math.degrees(delta1_rad)
        da1 = d1 + 2 * m
        rho_a1_star = get_rho_a_star(z1, gear_type)
        sw1 = None

    hf2_star = get_hf_star(z2, gear_type, is_wheel=True) or DEFAULT_HF_TYPE1_WHEEL
    df2 = d2 - 2 * hf2_star * m
    s2_star = get_s_star(z2, gear_type)
    st2 = s2_star * pt
    delta2_rad = st2 / d2
    delta2_deg = math.degrees(delta2_rad)

    if gear_type == 2:
        rho2_star, delta_c2_star = get_rho_delta_c_type2(z2)
        rho_a2_star = get_rho_a_star(z1, gear_type)
        Dc2 = d2 - 2 * delta_c2_star * m
        da2 = d2 + 2 * m * (1 + delta_c2_star - rho_a2_star * (1 - math.cos(delta2_rad)))
        rho2 = rho2_star * m
        sw2 = 2 * rho2 - Dc2 * math.sin(delta2_rad)
    else:
        rho2_star, delta_c2_star = get_rho_delta_c_type1_wheel(z1, z2)
        rho_a2_star = get_rho_a_star(z1, gear_type)
        Dc2 = d2 - 2 * delta_c2_star * m
        da2 = d2 + 2 * m * (1 + delta_c2_star - rho_a2_star * (1 - math.cos(delta2_rad)))
        rho2 = rho2_star * m
        sw2 = 2 * rho2 - Dc2 * math.sin(delta2_rad)

    return {
        "Тип передачи": gear_type,
        "z1": z1, "z2": z2, "m": m,
        "d1": d1, "d2": d2, "a": a,
        "pt": pt, "tau1_deg": tau1_deg,
        "da1": da1, "da2": da2,
        "df1": df1, "df2": df2,
        "st1": st1, "st2": st2,
        "sw1": sw1, "sw2": sw2,
        "delta1_deg": delta1_deg, "delta2_deg": delta2_deg,
        "hf1_star": hf1_star, "hf2_star": hf2_star,
        "rho1_star": rho1_star, "rho2_star": rho2_star,
        "delta_c1_star": delta_c1_star, "delta_c2_star": delta_c2_star,
        "s1_star": s1_star, "s2_star": s2_star,
        "rho_a1_star": rho_a1_star, "rho_a2_star": rho_a2_star,
    }


def calc_tolerances(a, m, da2, degree):
    if degree == 1:
        return {"Примечание": "Для степени точности 1 допуски не регламентируются."}
    return {
        "Степень точности": degree,
        "±fa (межосевое расстояние), мкм": lookup_range(TABLE9_FA, degree, a),
        "±fp (шаг), мкм": TABLE10_FP.get(degree),
        "Fda1 (биение вершин шестерни), мкм": lookup_range(TABLE11_FDA1, degree, m),
        "Fda2 (биение вершин колеса), мкм": lookup_fda2(degree, m, da2),
        "Отклонение da (колесо/шестерня), мкм": lookup_range(
            TABLE13_DA.get(degree, {}).get("wheel", {}), None, m),
        "Отклонение df (колесо/шестерня), мкм": lookup_range(
            TABLE14_DF.get(degree, {}).get("wheel", {}), None, m),
        "Отклонение st (толщина зуба), мкм": lookup_range(TABLE15_ST, degree, m),
        "Допуск на погрешность профиля ffr, мкм": lookup_range(TABLE16_FFR, degree, m),
        "Примечание": "Все значения — в мкм. Для перевода в мм разделите на 1000.",
    }


# ============================================================
# 4. ГЕНЕРАЦИЯ ИЗОБРАЖЕНИЯ (SVG)
# ============================================================

def generate_gear_svg(geo):
    """Создает SVG-картинку с чертежом передачи."""
    z1, z2 = geo["z1"], geo["z2"]
    d1, d2 = geo["d1"], geo["d2"]
    a = geo["a"]
    da1, da2 = geo["da1"], geo["da2"]
    df1, df2 = geo["df1"], geo["df2"]

    # Отступы и масштаб
    margin = 50
    # Общая ширина: половина шестерни + межосевое + половина колеса
    total_width_mm = (da1 / 2) + a + (da2 / 2)
    total_height_mm = max(da1, da2)

    # Размеры картинки (холста) в пикселях
    canvas_w = 400
    canvas_h = 250
    
    # Коэффициент масштабирования, чтобы всё влезло
    scale = min((canvas_w - margin * 2) / total_width_mm, (canvas_h - margin * 2) / total_height_mm)
    
    # Центры шестерни (1) и колеса (2)
    cx1 = margin + (da1 / 2) * scale
    cy = canvas_h / 2
    cx2 = cx1 + a * scale

    def get_gear_path(cx, cy, z, da, df, sc):
        path = ""
        for i in range(z):
            ang = 2 * math.pi / z
            a0 = i * ang
            a1 = a0 + ang * 0.25
            a2 = a0 + ang * 0.75
            a3 = a0 + ang
            
            p0 = (cx + (df/2)*sc*math.cos(a0), cy + (df/2)*sc*math.sin(a0))
            p1 = (cx + (da/2)*sc*math.cos(a1), cy + (da/2)*sc*math.sin(a1))
            p2 = (cx + (da/2)*sc*math.cos(a2), cy + (da/2)*sc*math.sin(a2))
            p3 = (cx + (df/2)*sc*math.cos(a3), cy + (df/2)*sc*math.sin(a3))
            
            if i == 0:
                path += f"M {p0[0]:.1f},{p0[1]:.1f} "
            path += f"L {p1[0]:.1f},{p1[1]:.1f} L {p2[0]:.1f},{p2[1]:.1f} L {p3[0]:.1f},{p3[1]:.1f} "
        path += "Z"
        return path

    # Отрисовка контуров зубьев (заливка и обводка)
    path1 = get_gear_path(cx1, cy, z1, da1, df1, scale)
    path2 = get_gear_path(cx2, cy, z2, da2, df2, scale)

    svg = [f'<svg width="{canvas_w}" height="{canvas_h}" viewBox="0 0 {canvas_w} {canvas_h}" xmlns="http://www.w3.org/2000/svg">']
    
    # Зубья
    svg.append(f'<path d="{path1}" fill="#e0e0e0" stroke="#333" stroke-width="1.5" />')
    svg.append(f'<path d="{path2}" fill="#e0e0e0" stroke="#333" stroke-width="1.5" />')
    
    # Делительные окружности (синий штрих-пунктир)
    svg.append(f'<circle cx="{cx1}" cy="{cy}" r="{d1/2*scale}" fill="none" stroke="#0066cc" stroke-width="1.5" stroke-dasharray="8,4,2,4" />')
    svg.append(f'<circle cx="{cx2}" cy="{cy}" r="{d2/2*scale}" fill="none" stroke="#0066cc" stroke-width="1.5" stroke-dasharray="8,4,2,4" />')

    # Осевые линии (красный штрих-пунктир)
    svg.append(f'<line x1="{cx1}" y1="{cy-da1/2*scale-15}" x2="{cx1}" y2="{cy+da1/2*scale+15}" stroke="#cc0000" stroke-width="1" stroke-dasharray="10,2,2,2" />')
    svg.append(f'<line x1="{cx2}" y1="{cy-da2/2*scale-15}" x2="{cx2}" y2="{cy+da2/2*scale+15}" stroke="#cc0000" stroke-width="1" stroke-dasharray="10,2,2,2" />')
    svg.append(f'<line x1="{cx1-da1/2*scale-15}" y1="{cy}" x2="{cx2+da2/2*scale+15}" y2="{cy}" stroke="#cc0000" stroke-width="1" stroke-dasharray="10,2,2,2" />')

    # Размерные линии (Межосевое расстояние)
    y_dim_a = cy - max(da1, da2)/2 * scale - 25
    svg.append(f'<line x1="{cx1}" y1="{y_dim_a}" x2="{cx2}" y2="{y_dim_a}" stroke="#333" stroke-width="1" />')
    svg.append(f'<line x1="{cx1}" y1="{y_dim_a-4}" x2="{cx1}" y2="{y_dim_a+4}" stroke="#333" stroke-width="1" />')
    svg.append(f'<line x1="{cx2}" y1="{y_dim_a-4}" x2="{cx2}" y2="{y_dim_a+4}" stroke="#333" stroke-width="1" />')
    svg.append(f'<text x="{(cx1+cx2)/2}" y="{y_dim_a-6}" text-anchor="middle" font-size="12" font-family="Arial" fill="#333">a = {a:.2f}</text>')

    # Размерные линии (Делительные диаметры)
    y_dim_d = cy + max(da1, da2)/2 * scale + 20
    # d1
    svg.append(f'<line x1="{cx1-d1/2*scale}" y1="{y_dim_d}" x2="{cx1+d1/2*scale}" y2="{y_dim_d}" stroke="#0066cc" stroke-width="1" />')
    svg.append(f'<text x="{cx1}" y="{y_dim_d+14}" text-anchor="middle" font-size="12" font-family="Arial" fill="#0066cc">d₁ = {d1:.2f}</text>')
    # d2
    svg.append(f'<line x1="{cx2-d2/2*scale}" y1="{y_dim_d}" x2="{cx2+d2/2*scale}" y2="{y_dim_d}" stroke="#0066cc" stroke-width="1" />')
    svg.append(f'<text x="{cx2}" y="{y_dim_d+14}" text-anchor="middle" font-size="12" font-family="Arial" fill="#0066cc">d₂ = {d2:.2f}</text>')

    svg.append('</svg>')
    
    # Кодируем в base64 для вывода во Flet
    svg_str = "".join(svg)
    b64_str = base64.b64encode(svg_str.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{b64_str}"


# ============================================================
# 5. FLET-ИНТЕРФЕЙС
# ============================================================

def main(page: ft.Page):
    page.title = "ГОСТ 13678-73"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20

    # Поля ввода
    tf_z1 = ft.TextField(label="Число зубьев шестерни (z1)", value="20", keyboard_type=ft.KeyboardType.NUMBER)
    tf_z2 = ft.TextField(label="Число зубьев колеса (z2)", value="40", keyboard_type=ft.KeyboardType.NUMBER)
    tf_m = ft.TextField(label="Модуль m, мм", value="0.5", keyboard_type=ft.KeyboardType.NUMBER)

    dd_type = ft.Dropdown(
        label="Тип передачи",
        options=[ft.dropdown.Option("1", "1 — ведущие колёса"), ft.dropdown.Option("2", "2 — ведущие шестерни")],
        value="2",
    )

    dd_degree = ft.Dropdown(
        label="Степень точности",
        options=[ft.dropdown.Option(str(i), str(i)) for i in range(2, 7)],
        value="4",
    )

    # Место для картинки (по умолчанию скрыто)
    image_display = ft.Image(
        src="",
        width=400,
        height=250,
        fit=ft.ImageFit.CONTAIN,
        visible=False,
    )
    
    # Обертка для картинки с рамкой
    image_container = ft.Container(
        content=image_display,
        alignment=ft.alignment.center,
        border=ft.border.all(1, ft.colors.GREY_300),
        border_radius=10,
        padding=5,
        visible=False,
    )

    result_text = ft.Text(value="", selectable=True, font_family="monospace", size=14)

    def calculate(e):
        try:
            z1 = int(tf_z1.value.strip())
            z2 = int(tf_z2.value.strip())
            m = float(tf_m.value.strip().replace(",", "."))
            gear_type = int(dd_type.value)
            degree = int(dd_degree.value)
        except (ValueError, TypeError):
            result_text.value = "❌ Ошибка: проверьте правильность ввода чисел."
            page.update()
            return

        if not (0.05 <= m <= 1.0):
            result_text.value = "❌ Ошибка: модуль должен быть в диапазоне 0,05–1,0 мм."
            page.update()
            return
        if z1 > 100 or z2 > 100:
            result_text.value = "❌ Ошибка: число зубьев не должно превышать 100."
            page.update()
            return
            
        warning = ""
        if z1 < 6 or z2 < 6:
            warning += "⚠️ Предупреждение: стандарт ориентирован на z ≥ 6.\n"
        if m not in MODULES_ROW1 and m not in MODULES_ROW2:
            warning += "⚠️ Модуль не входит в стандартные ряды (табл.1).\n"

        geo = calc_geometry(z1, z2, m, gear_type)
        tol = calc_tolerances(a=geo["a"], m=m, da2=geo["da2"], degree=degree)

        # 1. Генерируем картинку и включаем её отображение
        image_display.src = generate_gear_svg(geo)
        image_display.visible = True
        image_container.visible = True

        # 2. Формируем текст
        lines = [warning, "--- ГЕОМЕТРИЯ (табл.2) ---"]
        for k, v in geo.items():
            if isinstance(v, float):
                lines.append(f"{k}: {v:.4f}")
            else:
                lines.append(f"{k}: {v}")
        
        lines.append("\n--- ДОПУСКИ (табл.9–16) ---")
        for k, v in tol.items():
            lines.append(f"{k}: {v}")

        result_text.value = "\n".join(lines)
        page.update()

    btn_calc = ft.FilledButton(
        "Рассчитать",
        on_click=calculate,
        icon=ft.icons.CALCULATE,
        height=50,
        width=250
    )

    page.add(
        ft.Column(
            [
                ft.Text("Калькулятор по ГОСТ 13678-73", size=18, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                tf_z1,
                tf_z2,
                tf_m,
                dd_type,
                dd_degree,
                ft.Row([btn_calc], alignment=ft.MainAxisAlignment.CENTER),
                image_container, # Блок с картинкой
                ft.Divider(),
                result_text,
            ],
            spacing=15,
        )
    )

if __name__ == "__main__":
    ft.app(target=main)
