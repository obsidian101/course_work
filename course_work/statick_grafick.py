import matplotlib.pyplot as plt
import seaborn as sns
import os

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

def hist(HIST_DIR,df_clean):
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


def heatmap(df_clean,df_clean_corr, HEATMAP_DF_DIR):
    if df_clean_corr is not None:
        plt.figure(figsize=(len(df_clean_corr.columns),len(df_clean_corr.columns)))
        sns.heatmap(df_clean_corr, vmin=-1, vmax=1, annot=True)
        plt.title('corr')
        plt.tight_layout()
        save_path = os.path.join(HEATMAP_DF_DIR, "heatmap_corr.png")
        plt.savefig(save_path)
        plt.close()
    return df_clean


def heatmap_NoN(df_NoN, HEATMAP_NON_DIR):
    plt.figure(figsize=(12,8))
    sns.heatmap(df_NoN, vmin=-1, vmax=1)
    plt.title('Тепловая карта пропусков до очистки')
    plt.tight_layout()
    save_path = os.path.join(HEATMAP_NON_DIR, "heatmap_NoN_before.png")
    plt.savefig(save_path)
    plt.close()
    return df_NoN


def heatmap_df_clean_NoN(df_clean_NoN,HEATMAP_NON_DIR):
    plt.figure(figsize=(12,8))
    sns.heatmap(df_clean_NoN, vmin=-1, vmax=1, cmap='Greens')
    plt.title('Тепловая карта пропусков после очистки')
    plt.tight_layout()
    save_path = os.path.join(HEATMAP_NON_DIR, "heatmap_NoN_after.png")
    plt.savefig(save_path)
    plt.close()
    print('Графики созданы в файл')
    return df_clean_NoN

