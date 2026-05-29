import numpy as np
import pandas as pd

def counting(df):
    df_clean = df.copy()
    ful_count_missing = 0
    for i in range(len(df_clean.columns)):
        df_name = df_clean.columns[i]
        if str(df_clean[df_name].dtype) in ['int64', 'float64']:
            ful_count_missing += df_clean[df_name].isnull().sum()
    return ful_count_missing, df_clean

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


def missing_value(df_clean, df):
    df_NoN = df_clean.isnull().astype(int)
    df_NoN_columns = df_NoN.columns.tolist()
    list_warning_columns = {}
    len_df_before = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    len_df_after = len(df_clean)
    count_replace_missing = len_df_before - len_df_after
    count_del = 0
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
                count_del += df_clean.iloc[:, i].isnull().sum()
                list_warning_columns[f'{df_clean.columns[i]}_удалено'] = len(df_clean)
                df_clean[df_clean.columns[i]] = df_clean[df_clean.columns[i]].isnull().astype(int)
        else:
            continue

    return df_clean, count_missing, count_replace_missing, list_warning_columns, df_NoN, df_NoN_columns



def df_clean_nanvaluse(df_NoN, df_clean, df_NoN_columns):
    df_clean_NoN = df_clean.isnull().astype(int)
    for i in range(len(df_clean.columns)):
        df_NoN_columns[i] = f'{df_NoN.columns[i]}_NoN'
        df_NoN.columns = df_NoN_columns
    return df_clean_NoN

def info_replace_before(count_del,ful_count_missing,count_replace_missing, df_clean,list_warning_columns,columns_replace_type):
    info_replce = {
        'кол пропусков в базе' : ful_count_missing,
        'кол замен в базе' : count_replace_missing,
        'кол удаленных элементов в базе' : count_del,
        'Столбцы требующие внимания к содержанию' : list_warning_columns,
        'столбцы в которых изменены тип данных с str в numeric или datetime' : columns_replace_type
    }
    return info_replce


def estm(df_clean, df):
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
