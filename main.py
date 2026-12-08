# -*- coding: utf-8 -*-
import math
import io
import base64
import matplotlib
matplotlib.use('Agg') # Режим без окон для работы на телефонах
import matplotlib.pyplot as plt
import flet as ft

# ============================================================
# 1. ВСЕ ТАБЛИЦЫ И РАСЧЁТНЫЕ ФУНКЦИИ (БЕЗ ИЗМЕНЕНИЙ)
# ============================================================
# (Вставьте сюда все ваши словари: MODULES_ROW1 ... TABLE16_FFR)
# (Вставьте сюда функции: lookup_range, get_s_star, ... calc_tolerances)

# ============================================================
# 2. ФУНКЦИЯ ОТРИСОВКИ ЧЕРТЕЖА (MATPLOTLIB)
# ============================================================
def generate_gear_image(geo):
    d1, d2, a = geo["d1"], geo["d2"], geo["a"]
    da1, da2 = geo["da1"], geo["da2"]
    df1, df2 = geo["df1"], geo["df2"]

    # Создаем фигуру
    fig, ax = plt.subplots(figsize=(6, 4), dpi=120)
    
    # Центр 1-го колеса в (0,0), 2-го в (a, 0)
    center1 = (0, 0)
    center2 = (a, 0)

    # Рисуем окружности вершин (красный, пунктир)
    ax.add_patch(plt.Circle(center1, da1/2, color='red', fill=False, linestyle='--', alpha=0.6))
    ax.add_patch(plt.Circle(center2, da2/2, color='red', fill=False, linestyle='--', alpha=0.6))

    # Рисуем делительные окружности (синий, сплошная)
    ax.add_patch(plt.Circle(center1, d1/2, color='blue', fill=False, linewidth=1.5))
    ax.add_patch(plt.Circle(center2, d2/2, color='blue', fill=False, linewidth=1.5))

    # Рисуем окружности впадин (зеленый, пунктир)
    ax.add_patch(plt.Circle(center1, df1/2, color='green', fill=False, linestyle=':', alpha=0.6))
    ax.add_patch(plt.Circle(center2, df2/2, color='green', fill=False, linestyle=':', alpha=0.6))

    # Центры
    ax.plot([0, a], [0, 0], 'ko-', markersize=3, linewidth=1) # Ось и центры

    # Текстовые подписи
    ax.text(0, 0, 'O1', fontsize=9, ha='right', va='top')
    ax.text(a, 0, 'O2', fontsize=9, ha='left', va='top')
    
    # Подпись межосевого расстояния
    ax.annotate(f'a={a:.3f}', xy=(a/2, 0), xytext=(a/2, 2), 
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.2"),
                ha='center', fontsize=10, color='black')

    # Настройки графика
    ax.set_aspect('equal') # Одинаковый масштаб по X и Y
    ax.axis('off') # Скрыть оси координат
    
    # Настройка границ отображения, чтобы все влезло
    max_r = max(da1/2, da2/2)
    ax.set_xlim(-max_r - 2, a + max_r + 2)
    ax.set_ylim(-max_r - 5, max_r + 5)
    
    # Сохранение в поток байтов
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches='tight', transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf.read()

# ============================================================
# 3. ИНТЕРФЕЙС FLET
# ============================================================
def main(page: ft.Page):
    page.title = "ГОСТ 13678-73"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 10

    # --- Элементы для ввода ---
    tf_z1 = ft.TextField(label="Число зубьев шестерни (z1)", value="20", keyboard_type=ft.KeyboardType.NUMBER)
    tf_z2 = ft.TextField(label="Число зубьев колеса (z2)", value="40", keyboard_type=ft.KeyboardType.NUMBER)
    tf_m = ft.TextField(label="Модуль m, мм", value="0.5", keyboard_type=ft.KeyboardType.NUMBER)
    dd_type = ft.Dropdown(label="Тип", options=[ft.dropdown.Option("1", "1"), ft.dropdown.Option("2", "2")], value="2")
    dd_degree = ft.Dropdown(label="Степень точности", options=[ft.dropdown.Option(str(i), str(i)) for i in range(2, 7)], value="4")

    # --- Блок с результатами (текст) ---
    results_text = ft.Text(value="", selectable=True, font_family="monospace", size=12)

    # --- Блок с картинкой ---
    img_view = ft.Image(visible=False, fit=ft.ImageFit.CONTAIN)

    # --- Логика расчёта ---
    def calculate(e):
        try:
            z1 = int(tf_z1.value)
            z2 = int(tf_z2.value)
            m = float(tf_m.value.replace(",", "."))
            gear_type = int(dd_type.value)
            degree = int(dd_degree.value)
        except:
            results_text.value = "Ошибка ввода данных."
            page.update()
            return

        geo = calc_geometry(z1, z2, m, gear_type)
        tol = calc_tolerances(a=geo["a"], m=m, da2=geo["da2"], degree=degree)

        # 1. Формируем текст
        lines = ["--- ГЕОМЕТРИЯ ---"]
        for k, v in geo.items():
            lines.append(f"{k}: {v:.3f}" if isinstance(v, float) else f"{k}: {v}")
        lines.append("\n--- ДОПУСКИ ---")
        for k, v in tol.items():
            lines.append(f"{k}: {v}")
        results_text.value = "\n".join(lines)

        # 2. Генерируем картинку
        try:
            img_bytes = generate_gear_image(geo)
            img_base64 = base64.b64encode(img_bytes).decode("utf-8")
            img_view.src_base64 = img_base64
            img_view.visible = True
        except Exception as ex:
            print("Ошибка отрисовки:", ex)

        page.update()

    btn_calc = ft.FilledButton("Рассчитать", icon=ft.icons.CALCULATE, on_click=calculate, height=45)

    # --- Вкладки (Tabs) ---
    # Вкладка 1: Ввод и текст
    tab_input = ft.Column([
        tf_z1, tf_z2, tf_m, dd_type, dd_degree,
        ft.Row([btn_calc], alignment=ft.MainAxisAlignment.CENTER),
        ft.Divider(),
        ft.Container(content=results_text, expand=True, padding=5)
    ], scroll=ft.ScrollMode.AUTO)

    # Вкладка 2: Схема
    tab_image = ft.Column([
        ft.Text("Схема зацепления", weight=ft.FontWeight.BOLD),
        ft.Container(content=img_view, alignment=ft.alignment.center, expand=True)
    ], scroll=ft.ScrollMode.AUTO)

    # Добавляем вкладки на страницу
    page.add(
        ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(text="Расчёт", icon=ft.icons.KEYBOARD, content=tab_input),
                ft.Tab(text="Схема", icon=ft.icons.ARCHITECTURE, content=tab_image),
            ],
            expand=1,
        )
    )

ft.app(target=main)
