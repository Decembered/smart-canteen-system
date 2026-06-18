import numpy as np
import pandas as pd


def pearson_correlation(df, col_x, col_y):
    from scipy import stats
    clean = df[[col_x, col_y]].dropna().copy()
    clean[col_x] = pd.to_numeric(clean[col_x], errors="coerce")
    clean[col_y] = pd.to_numeric(clean[col_y], errors="coerce")
    clean = clean.dropna()
    if len(clean) < 3:
        return {"r": None, "p_value": None, "interpretation": "数据不足"}
    r, p = stats.pearsonr(clean[col_x].values, clean[col_y].values)
    if abs(r) < 0.3:
        strength = "弱"
    elif abs(r) < 0.7:
        strength = "中等"
    else:
        strength = "强"
    direction = "正" if r > 0 else "负"
    sig = "显著" if p < 0.05 else "不显著"
    return {
        "r": round(r, 4),
        "p_value": round(p, 6),
        "interpretation": f"{strength}{direction}相关 ({sig}, p={p:.4f})",
    }


def correlation_matrix(df, columns):
    from scipy import stats
    clean = df[columns].dropna().copy()
    for c in columns:
        clean[c] = pd.to_numeric(clean[c], errors="coerce")
    clean = clean.dropna()
    n = len(columns)
    matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = 1.0
            else:
                r, _ = stats.pearsonr(clean[columns[i]].values, clean[columns[j]].values)
                matrix[i][j] = round(r, 3)
    return pd.DataFrame(matrix, index=columns, columns=columns)


def weekday_weekend_comparison(df, value_col, is_workday_col="is_workday"):
    from scipy import stats
    if is_workday_col not in df.columns:
        return None
    df = df.copy()
    df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
    df[is_workday_col] = pd.to_numeric(df[is_workday_col], errors="coerce")
    weekday = df[df[is_workday_col] == 1][value_col].dropna()
    weekend = df[df[is_workday_col] == 0][value_col].dropna()
    if len(weekday) < 2 or len(weekend) < 2:
        return None
    t_stat, p_val = stats.ttest_ind(weekday, weekend)
    return {
        "weekday_mean": round(weekday.mean(), 2),
        "weekend_mean": round(weekend.mean(), 2),
        "t_statistic": round(t_stat, 4),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05,
    }
