import pandas as pd
import os
import shutil



from loader import leader, base_info
from data_clean import counting, replace_dtype, del_emissions, missing_value, estm, df_clean_nanvaluse, info_replace_before
from statick_grafick import info_df_cleen, hist, heatmap, heatmap_NoN, heatmap_df_clean_NoN
from report import generate_html_report

def set_dir():


    output_dir = 'graphs'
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
    return output_dir, SCRIPT_DIR, REPORT_DIR, HIST_DIR, HEATMAP_DF_DIR, HEATMAP_NON_DIR
output_dir, SCRIPT_DIR, REPORT_DIR, HIST_DIR, HEATMAP_DF_DIR, HEATMAP_NON_DIR = set_dir()

def config():
    pd.set_option('display.width', None)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.float_format', '{:.2f}'.format)
config()

def main():
    file_name = r""  # <--  укзать путь до dataseat в кавычках.
    df = leader(file_name)                                 # данные лежат в папке dataset
    info = base_info(df)

    ful_count_missing, df_clean = counting(df)

    df_clean, columns_replace_type = replace_dtype(df_clean, df)

    df_clean, list_emissins, count_emissions = del_emissions(df_clean)

    df_clean, count_missing, count_replace_missing, list_warning_columns, df_NoN, df_NoN_columns, count_del = missing_value(df_clean, df)

    df_clean_NoN = df_clean_nanvaluse(df_NoN, df_clean, df_NoN_columns)

    info_replace = info_replace_before(count_del, ful_count_missing, count_replace_missing, df_clean, list_warning_columns,
                                       columns_replace_type)

    estimation = estm(df_clean, df)

# __________________________________________________________

    df_clean, info_result, df_clean_std, df_clean_corr = info_df_cleen(df_clean)

    df_clean = hist(HIST_DIR,df_clean)

    df_clean = heatmap(df_clean,df_clean_corr, HEATMAP_DF_DIR)

    df_NoN = heatmap_NoN(df_NoN, HEATMAP_NON_DIR)

    df_clean_NoN = heatmap_df_clean_NoN(df_clean_NoN,HEATMAP_NON_DIR)

# _______________________________________________________________

    numeric_cols = df_clean.select_dtypes(include='number').columns.tolist()

    output_html_path = os.path.join(REPORT_DIR, "report.html")

    generate_html_report(
        output_html=output_html_path,
        ful_count_missing=ful_count_missing,
        columns_replace_type=columns_replace_type,
        list_emissins=list_emissins,
        info_replce=info_replace,
        estimation=estimation,
        info_result=info_result,
        numeric_cols=numeric_cols,
        hist_dir=HIST_DIR,
        heatmap_df_dir=HEATMAP_DF_DIR,
        heatmap_non_dir=HEATMAP_NON_DIR
    )
    print("Готово! Откройте report.html в папке отчёта.")
main()















