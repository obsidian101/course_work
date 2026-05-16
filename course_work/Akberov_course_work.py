# pip install numpy pandas matplotlib seaborn
# Запуск кода и базовая информация по коду
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import shutil


# pip install numpy pandas matplotlib seaborn

output_dir = 'graphs'  # имя папки
os.makedirs(output_dir, exist_ok=True)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(SCRIPT_DIR, "report")

HIST_DIR = os.path.join(REPORT_DIR, "hist")
HEATMAP_DF_DIR = os.path.join(REPORT_DIR, "heatmap_df")
HEATMAP_NON_DIR = os.path.join(REPORT_DIR, "heatmap_NoN")

for i in [HIST_DIR, HEATMAP_DF_DIR, HEATMAP_NON_DIR]:
    if os.path.exists(i):
        shutil.rmtree(i)
    os.makedirs(i, exist_ok=True)


pd.set_option('display.width', None)
pd.set_option('display.max_columns', None)

def leader(file_name):
    if file_name.endswith('.csv'):
        df = pd.read_csv(file_name, encoding='windows-1251')
    elif file_name.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(file_name)
    else:
        raise ValueError('Поддерживается только csv и Excel')
    return df

def base_info(df):
    info = {
        'shape': df.shape,
        'columns': df.columns.tolist(),
        'type': df.dtypes.astype(str).to_dict()
    }
    return info

file_name = r"C:\Users\Пима\Downloads\UberDataset.csv" # <--  путь до dataseat в кавычках
df = leader(file_name)
pd.set_option('display.float_format', '{:.2f}'.format)

# _________________________________________________________________________________________________
#очистка данных замена
def counting(df):
    df_clean = df.copy()
    ful_count_missing = 0
    for i in range(len(df_clean.columns)):
        df_name = df_clean.columns[i]
        if str(df_clean[df_name].dtype) in ['int64', 'float64']:
            ful_count_missing += df_clean[df_name].isnull().sum()
    return ful_count_missing, df_clean
ful_count_missing, df_clean = counting(df)

def replace_dtype(df_clean,df):
    columns_replace_type = []
    for i in range(len(df_clean.columns)):
        df_name = df_clean.columns[i]
        if str(df_clean[df_name].dtype) in ['int64','float64']:
            if len(df_clean[df_name].unique()) / len(df_clean) > 0.97:
                df_clean[df_name] = df_clean[df_name].astype(str)
            if 20 >= len(df_clean[df_name].unique()) > 2:
                df_clean[df_name] = df_clean[df_name].astype('category')


        if str(df_clean[df_name].dtype) in ['str','string', 'object']:
            df_clean[df_name] = pd.to_datetime(df_clean[df_name], errors='coerce')
            if df_clean[df_name].notna().sum() > df[df.columns[i]].notna().sum() * 0.8:
                columns_replace_type.append(df_clean.columns[i])
            else:
                df_clean[df_name] = df[df.columns[i]]
        if str(df_clean[df_name].dtype) in ['str', 'string', 'object']:
            df_clean[df_name] = pd.to_numeric(df_clean[df_name], errors = 'coerce')
            if df_clean[df_name].notna().sum() > df[df_name].notna().sum() * 0.8:
                columns_replace_type.append(df_clean.columns[i])
            else:
                df_clean[df_name] = df[df.columns[i]]

    return df_clean, columns_replace_type

df_clean, columns_replace_type = replace_dtype(df_clean,df)

def del_emissions(df_clean):
    list_emissions = {}
    for i in range(len(df_clean.columns)):
        count_emissions = 0
        if str(df_clean[df_clean.columns[i]].dtype) in ['int64','float64']:
            qr1 = df_clean[df_clean.columns[i]].quantile(0.25)
            qr3 = df_clean[df_clean.columns[i]].quantile(0.75)
            IQR = qr3 - qr1
            for j in range(len(df_clean)):
                if df_clean.iloc[j,i] > qr3 + 3 * IQR or df_clean.iloc[j,i] < qr1 - 3 * IQR:
                    count_emissions +=1
                    df_clean.iloc[j, i] = np.nan
                list_emissions[f'{df_clean.columns[i]}_emissions'] = count_emissions

    return df_clean, list_emissions, count_emissions
df_clean, list_emissins, count_emissions = del_emissions(df_clean)


def missing_value(df_clean):
    df_NoN = df_clean.isnull().astype(int)
    df_NoN_columns = df_NoN.columns.tolist()
    list_warning_columns = {}
    len_df_before = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    len_df_after = len(df_clean)
    count_replace_missing = len_df_before - len_df_after
    for i in range(len(df_clean.columns)):
        df_NoN_columns[i] = f'{df_NoN.columns[i]}_NoN'
        df_NoN.columns = df_NoN_columns
        if str(df_clean.iloc[:, i].dtype) in ['int64','float64']:
            count_missing = df_clean.iloc[:, i].isnull().sum()
            if (count_missing / len(df)) * 100 < 5:
                list_warning_columns[f'{df_clean.columns[i]}_заменено'] = count_missing
                count_replace_missing += df_clean.iloc[:, i].isnull().sum()
                df_clean.iloc[:, i] = df_clean.iloc[:, i].fillna(df_clean.iloc[:, i].mean())
            elif 5 <= (count_missing / len(df)) * 100 < 15:
                list_warning_columns[f'{df_clean.columns[i]}_заменено'] = count_missing
                count_replace_missing += df_clean.iloc[:, i].isnull().sum()
                df_clean.iloc[:, i] = df_clean.iloc[:, i].fillna(df_clean.iloc[:, i].median())
            elif 15 <= (count_missing / len(df)) * 100 < 25:
                list_warning_columns[f'{df_clean.columns[i]}_заменено'] = count_missing
                count_replace_missing += df_clean.iloc[:, i].isnull().sum()
                df_clean.iloc[:, i] = df_clean.iloc[:, i].interpolate(method='linear')
            elif (count_missing / len(df)) * 100 >= 25:
                list_warning_columns[f'{df_clean.columns[i]}_удалено'] = len(df_clean)
                df_clean[df_clean.columns[i]] = df_clean[df_clean.columns[i]].isnull().astype(int)
        else:
            continue

    return df_clean, count_missing, count_replace_missing, list_warning_columns, df_NoN, df_NoN_columns


df_clean, count_missing, count_replace_missing, list_warning_columns, df_NoN, df_NoN_columns = missing_value(df_clean)

df_clean_NoN = df_clean.isnull().astype(int)
for i in range(len(df_clean.columns)):
    df_NoN_columns[i] = f'{df_NoN.columns[i]}_NoN'
    df_NoN.columns = df_NoN_columns


info_replce = {
    'кол пропусков в базе' : ful_count_missing,
    'кол замен в базе' : count_replace_missing,
    'кол удаленных элементов в базе' : df.size - df_clean.size,
    'Столбцы требующие внимания к содержанию' : list_warning_columns,
    'столбцы в которых изменены тип данных с str в numeric или datetime' : columns_replace_type
}


def estm(df_clean):
    estimation = {}
    for i in range(len(df_clean.columns)):
        score = 0
        if str(df_clean[df_clean.columns[i]].dtype) in ['int64', 'float64'] and len(df_clean[df_clean.columns[i]].unique()) > 20:
            if df_clean.iloc[:, i].mean() == 0 or df_clean.iloc[:, i].median() == 0 or df_clean.iloc[:, i].std() == 0 or df.iloc[:, i].median() == 0:
                continue

            estimation_median = abs((df.iloc[:, i].median() - df_clean.iloc[:, i].median()) / df.iloc[:, i].median() * 100)
            iqr_df = np.percentile(df.iloc[:, i], 75) - np.percentile(df.iloc[:, i], 25)
            iqr_df_clea = np.percentile(df_clean.iloc[:, i], 75) - np.percentile(df_clean.iloc[:, i], 25)
            full_iqr = (iqr_df - iqr_df_clea) / iqr_df_clea * 100
            if full_iqr < 10:
                score += 3
            elif 10 <= full_iqr < 25:
                score += 2
            elif 25 <= full_iqr < 40:
                score += 1
            elif full_iqr >= 40:
                score -= 1

            if estimation_median < 5:
                score += 3
            elif 5 <= estimation_median < 15:
                score += 2
            elif 10 <= estimation_median < 25:
                score += 0.5
            elif estimation_median >= 25:
                score -= 1


            if score >= 4.7:
                estimation[f"{df_clean.columns[i]}"] = f'Качество данных {df_clean.columns[i]} после: удаления пропусков, дубликатов, выбросов и изменения типов данных - Отлично'
            elif score >= 3.7:
                estimation[f"{df_clean.columns[i]}"] = f'Качество данных {df_clean.columns[i]} после: удаления пропусков, дубликатов, выбросов и изменения типов данных - Хорошошее'
            elif score >= 2.7:
                estimation[f"{df_clean.columns[i]}"] = f'Качество данных {df_clean.columns[i]} после: удаления пропусков, дубликатов, выбросов и изменения типов данных - Удовлетворительное - все еще репрезентативен'
            else:
                estimation[f"{df_clean.columns[i]}"] = f'{df_clean.columns[i]} скорее всего в полученых данных слишком много выбросов или пропусков проверьте list_warning_columns'
    return estimation
estimation  = estm(df_clean)

# ________________________________________________________________________________________________________________________________
# craphics and st

def info_df_cleen(df_clean):
    info_result = {}
    df_clean_shape = df_clean.shape
    df_clean_median = 0
    df_clean_mean = 0
    df_clean_std = 0
    strong_corr = []
    df_clean_corr = None
    IQR = 0

    if len(df_clean.select_dtypes(include='number').columns.tolist()) >= 2:
        df_clean_corr = df_clean.select_dtypes(include= 'number').corr()
        for i in range(len(df_clean_corr.select_dtypes(include='number'))):
            for j in range(i + 1, len(df_clean_corr.select_dtypes(include='number'))):
                if abs(df_clean_corr.iloc[i, j]) > 0.3:
                    strong_corr.append([df_clean_corr.columns[i],df_clean_corr.columns[j], float(df_clean_corr.iloc[i,j])])
        info_result['значимая кореляция'] = strong_corr

    else:
        info_result['значемая кореляция'] = ('Недостаточно действительн числовых столбцов')

    for i in range(len(df_clean.columns)):
        if str(df_clean[df_clean.columns[i]].dtype) in ['int64','float64']:

            q1 = df_clean.iloc[:, i].quantile(0.25)
            q3 = df_clean.iloc[:, i].quantile(0.75)
            IQR = q3 - q1
            df_clean_median = df_clean.iloc[:, i].median()
            df_clean_mean = df_clean.iloc[:, i].mean()

            df_clean_std = df_clean.iloc[:, i].std()

            info_result[f'информация по {df_clean.columns[i]}'] = f'Размер {df_clean_shape}, межквартильный интервал - {IQR}, медиана {df_clean_median}, ср.знач {df_clean_mean}, стандартное отклонение {df_clean_std}'
    return df_clean, info_result, df_clean_std, df_clean_corr
df_clean, info_result, df_clean_std, df_clean_corr = info_df_cleen(df_clean)

def hist(df_clean):
    print('Дождитесь сообщения о завершении создания графиков')
    for i in range(len(df_clean.columns)):
        if str(df_clean.iloc[:, i].dtype) in ['int64', 'float64']:
            plt.figure()
            df_clean[df_clean.columns[i]].hist()
            plt.title(f'гистограмма {df_clean.columns[i]}')
            plt.tight_layout()
            save_path = os.path.join(HIST_DIR, f"hist_{df_clean.columns[i]}.png")
            plt.savefig(save_path)
            plt.close()
    return df_clean

df_clean = hist(df_clean)

def heatmap(df_clean,df_clean_corr):
    if df_clean_corr is not None:
        plt.figure(figsize=(len(df_clean_corr.columns),len(df_clean_corr.columns)))
        sns.heatmap(df_clean_corr, vmin=-1, vmax=1, annot=True)
        plt.title('corr')
        plt.tight_layout()
        save_path = os.path.join(HEATMAP_DF_DIR, "heatmap_corr.png")
        plt.savefig(save_path)
        plt.close()
    return df_clean

df_clean = heatmap(df_clean, df_clean_corr)

def heatmap_NoN(df_NoN):
    plt.figure(figsize=(12,8))
    sns.heatmap(df_NoN, vmin=-1, vmax=1)
    plt.title('Тепловая карта пропусков до очистки')
    plt.tight_layout()
    save_path = os.path.join(HEATMAP_NON_DIR, "heatmap_NoN_before.png")
    plt.savefig(save_path)
    plt.close()
    return df_NoN

df_NoN = heatmap_NoN(df_NoN)
def heatmap_df_clean_NoN(df_clean_NoN):
    plt.figure(figsize=(12,8))
    sns.heatmap(df_clean_NoN, vmin=-1, vmax=1, cmap='Greens')
    plt.title('Тепловая карта пропусков после очистки')
    plt.tight_layout()
    save_path = os.path.join(HEATMAP_NON_DIR, "heatmap_NoN_after.png")
    plt.savefig(save_path)
    plt.close()
    return df_clean_NoN

df_clean_NoN = heatmap_df_clean_NoN(df_clean_NoN)
print('Графики созданы в файл')

# _______________________________________________________________________________
numeric_cols = df_clean.select_dtypes(include='number').columns.tolist()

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

# Создаём отчёт в корне REPORT_DIR
output_html_path = os.path.join(REPORT_DIR, "report.html")
generate_html_report(
    output_html=output_html_path,
    ful_count_missing=ful_count_missing,
    columns_replace_type=columns_replace_type,
    list_emissins=list_emissins,          # переменная с опечаткой, как в вашем коде
    info_replce=info_replce,
    estimation=estimation,
    info_result=info_result,
    numeric_cols=numeric_cols,
    hist_dir=HIST_DIR,
    heatmap_df_dir=HEATMAP_DF_DIR,
    heatmap_non_dir=HEATMAP_NON_DIR
)

print("Готово! Откройте report.html в папке отчёта.")



























