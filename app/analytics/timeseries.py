import numpy as np
import pandas as pd


def moving_average(series, window=7):
    return series.rolling(window=window, min_periods=1).mean()


def weighted_moving_average(series, weights=None):
    if weights is None:
        weights = np.arange(1, len(series) + 1, dtype=float)
        weights = weights / weights.sum()
    n = len(weights)
    result = series.rolling(window=n, min_periods=1).apply(
        lambda x: np.dot(x[-len(weights):], weights[-len(x):]) / weights[-len(x):].sum(),
        raw=True
    )
    return result


def trend_decomposition(series, period=7):
    if len(series) < period * 2:
        return {
            "trend": moving_average(series, period),
            "seasonal": pd.Series(0, index=series.index),
            "residual": series - moving_average(series, period),
        }
    try:
        from statsmodels.tsa.seasonal import seasonal_decompose
        s = series.dropna()
        if len(s) < period * 2:
            raise ValueError
        result = seasonal_decompose(s, model="additive", period=period, extrapolate_trend="freq")
        return {
            "trend": result.trend,
            "seasonal": result.seasonal,
            "residual": result.resid,
        }
    except Exception:
        trend = moving_average(series, period)
        day_avg = series.groupby(series.index.dayofweek).mean()
        overall_mean = series.mean()
        seasonal = pd.Series(
            [day_avg.get(d, 0) - overall_mean for d in series.index.dayofweek],
            index=series.index
        )
        residual = series - trend - seasonal
        return {"trend": trend, "seasonal": seasonal, "residual": residual}


def detect_trend_direction(series, window=14):
    if len(series) < window:
        return "数据不足"
    recent = series.tail(window).dropna()
    if len(recent) < 3:
        return "数据不足"
    x = np.arange(len(recent), dtype=float)
    slope = np.polyfit(x, recent.values, 1)[0]
    std = recent.std()
    if std == 0:
        return "稳定"
    normalized_slope = slope / std * len(recent)
    if normalized_slope > 1.5:
        return "上升"
    elif normalized_slope < -1.5:
        return "下降"
    return "稳定"
