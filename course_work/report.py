import os


def generate_html_report(
    output_html,
    ful_count_missing,
    columns_replace_type,
    list_emissins,
    info_replce,
    estimation,
    info_result,
    numeric_cols,
    hist_dir,
    heatmap_df_dir,
    heatmap_non_dir
):
    # Стили для красивого отображения
    style = """
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1e1e1e;
            color: #d4d4d4;
            margin: 20px;
        }
        h1, h2, h3 {
            color: #569cd6;
        }
        .section {
            background: #2d2d2d;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.4);
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin-top: 10px;
        }
        th, td {
            padding: 10px 12px;
            border: 1px solid #444;
            text-align: left;
        }
        th {
            background: #3c3c3c;
        }
        .scroll-container {
            overflow-x: auto;
            white-space: nowrap;
            padding: 15px 0;
            background: #252526;
            border-radius: 8px;
        }
        .scroll-container img {
            display: inline-block;
            height: 300px;
            margin-right: 20px;
            border-radius: 6px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.5);
            vertical-align: top;
        }
        .heatmap-img {
            max-width: 100%;
            margin-top: 10px;
            border-radius: 8px;
        }
        ul {
            list-style-type: square;
        }
        .badge {
            background: #569cd6;
            color: #1e1e1e;
            padding: 2px 8px;
            border-radius: 10px;
            font-weight: bold;
            font-size: 0.9em;
        }
    </style>
    """

    # Функция для превращения словаря в HTML-таблицу
    def dict_to_table(d, key_title="Параметр", val_title="Значение"):
        rows = ""
        for k, v in d.items():
            if isinstance(v, dict):
                v = ", ".join([f"{kk}: {vv}" for kk, vv in v.items()])
            elif isinstance(v, list):
                v = "<br>".join([str(x) for x in v])
            rows += f"<tr><td>{k}</td><td>{v}</td></tr>"
        return f"<table><tr><th>{key_title}</th><th>{val_title}</th></tr>{rows}</table>"

    # Обработка выбросов (извлекаем имя столбца без '_emissions')
    emissions_rows = ""
    for k, v in list_emissins.items():
        if k.endswith("_emissions"):
            col_name = k[:-10]  # убираем суффикс
            emissions_rows += f"<tr><td>{col_name}</td><td>{v}</td></tr>"
    emissions_table = f"<table><tr><th>Столбец</th><th>Количество выбросов</th></tr>{emissions_rows}</table>" if emissions_rows else "<p>Нет данных о выбросах.</p>"

    # Оценка качества
    estimation_rows = ""
    for col, msg in estimation.items():
        estimation_rows += f"<tr><td>{col}</td><td>{msg}</td></tr>"
    estimation_table = f"<table><tr><th>Столбец</th><th>Оценка</th></tr>{estimation_rows}</table>" if estimation_rows else "<p>Нет данных.</p>"

    # Значимые корреляции
    if 'значимая кореляция' in info_result and isinstance(info_result['значимая кореляция'], list):
        corr_rows = ""
        for pair in info_result['значимая кореляция']:
            corr_rows += f"<tr><td>{pair[0]}</td><td>{pair[1]}</td><td>{pair[2]:.3f}</td></tr>"
        corr_table = f"<table><tr><th>Столбец 1</th><th>Столбец 2</th><th>Коэффициент</th></tr>{corr_rows}</table>"
    else:
        corr_table = "<p>Значимых корреляций не найдено или недостаточно числовых столбцов.</p>"

    # Информация по каждому столбцу из info_result
    col_info_rows = ""
    for k, v in info_result.items():
        if k.startswith("информация по "):
            col_name = k[len("информация по "):]
            col_info_rows += f"<tr><td>{col_name}</td><td>{v}</td></tr>"
    col_info_table = f"<table><tr><th>Столбец</th><th>Статистики</th></tr>{col_info_rows}</table>" if col_info_rows else "<p>Нет данных.</p>"

    # Галерея гистограмм (горизонтальная прокрутка)
    hist_images = ""
    if numeric_cols:
        for col in numeric_cols:
            img_path = f"hist/hist_{col}.png"
            # Проверим, существует ли файл (вдруг не сохранился)
            if os.path.exists(os.path.join(hist_dir, f"hist_{col}.png")):
                hist_images += f'<img src="{img_path}" alt="{col}" title="{col}">'
        if hist_images:
            hist_block = f'<div class="scroll-container">{hist_images}</div>'
        else:
            hist_block = "<p>Гистограммы не найдены (возможно, нет числовых столбцов).</p>"
    else:
        hist_block = "<p>Нет числовых столбцов для отображения гистограмм.</p>"

    # Тепловые карты
    heatmap_corr_img = ""
    if os.path.exists(os.path.join(heatmap_df_dir, "heatmap_corr.png")):
        heatmap_corr_img = f'<img class="heatmap-img" src="heatmap_df/heatmap_corr.png" alt="Корреляционная матрица">'
    else:
        heatmap_corr_img = "<p>Корреляционная матрица не построена (недостаточно числовых столбцов).</p>"

    heatmap_non_img = ""
    heatmap_non_before = ""
    if os.path.exists(os.path.join(heatmap_non_dir, "heatmap_NoN_before.png")):
        heatmap_non_before = f'<img class="heatmap-img" src="heatmap_NoN/heatmap_NoN_before.png" alt="Пропуски до очистки">'
    else:
        heatmap_non_before = "<p>Тепловая карта пропусков до очистки не построена.</p>"

    # Тепловая карта пропусков ПОСЛЕ очистки
    heatmap_non_after = ""
    if os.path.exists(os.path.join(heatmap_non_dir, "heatmap_NoN_after.png")):
        heatmap_non_after = f'<img class="heatmap-img" src="heatmap_NoN/heatmap_NoN_after.png" alt="Пропуски после очистки">'
    else:
        heatmap_non_after = "<p>Тепловая карта пропусков после очистки не построена.</p>"

    # Собираем весь HTML
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Отчёт по очистке данных</title>
    {style}
</head>
<body>
    <h1> Отчёт о предобработке данных</h1>

    <div class="section">
        <h2> Общая информация о пропусках и заменаx</h2>
        {dict_to_table(info_replce)}
    </div>

    <div class="section">
        <h2>️ Выбросы (заменены на NaN)</h2>
        {emissions_table}
    </div>

    <div class="section">
        <h2> Оценка качества столбцов после очистки</h2>
        {estimation_table}
    </div>

    <div class="section">
        <h2> Значимые корреляции (|r| > 0.3)</h2>
        {corr_table}
    </div>

    <div class="section">
        <h2> Статистическая информация по числовым столбцам</h2>
        {col_info_table}
    </div>

    <div class="section">
        <h2> Корреляционная матрица (heatmap)</h2>
        {heatmap_corr_img}
    </div>

        <div class="section">
        <h2>️ Тепловая карта пропусков ДО очистки</h2>
        {heatmap_non_before}
    </div>

    <div class="section">
        <h2> Тепловая карта пропусков ПОСЛЕ очистки</h2>
        {heatmap_non_after}
    </div>

    <div class="section">
        <h2> Гистограммы числовых признаков</h2>
        {hist_block}
    </div>

    <p style="text-align: center; color: #888;">Отчёт сгенерирован автоматически</p>
</body>
</html>"""

    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"HTML-отчёт сохранён: {output_html}")


