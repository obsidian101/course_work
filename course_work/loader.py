import pandas as pd
# pip install numpy pandas matplotlib seaborn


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




