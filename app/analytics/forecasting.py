import numpy as np
import pandas as pd


def simple_exponential_smoothing(series, alpha=0.3):
    result = [series.iloc[0]]
    for i in range(1, len(series)):
        result.append(alpha * series.iloc[i] + (1 - alpha) * result[-1])
    return pd.Series(result, index=series.index)


def holt_winters_forecast(series, forecast_periods=7, seasonal_period=7):
    n = len(series)
    if n < seasonal_period * 2:
        return linear_trend_forecast(series, forecast_periods)

    level = series.iloc[:seasonal_period].mean()
    trend = (series.iloc[seasonal_period:2 * seasonal_period].mean() - series.iloc[:seasonal_period].mean()) / seasonal_period
    seasonal = [series.iloc[i] - level for i in range(seasonal_period)]

    alpha, beta, gamma = 0.3, 0.1, 0.3
    levels = [level]
    trends = [trend]
    seasonals = list(seasonal)
    fitted = []

    for t in range(n):
        if t < seasonal_period:
            fitted.append(level + trend + seasonal[t % seasonal_period])
            continue
        s_idx = t - seasonal_period
        prev_level = levels[-1]
        prev_trend = trends[-1]
        l = alpha * (series.iloc[t] - seasonals[s_idx]) + (1 - alpha) * (prev_level + prev_trend)
        b = beta * (l - prev_level) + (1 - beta) * prev_trend
        s = gamma * (series.iloc[t] - l) + (1 - gamma) * seasonals[s_idx]
        levels.append(l)
        trends.append(b)
        seasonals.append(s)
        fitted.append(l + b + s)

    last_level = levels[-1]
    last_trend = trends[-1]
    residuals = series.values - np.array(fitted[:n])
    sigma = np.std(residuals) if len(residuals) > 1 else 0

    forecasts = []
    last_date = series.index[-1]
    if hasattr(last_date, 'freq') and last_date.freq:
        future_dates = pd.date_range(start=last_date + last_date.freq, periods=forecast_periods, freq=last_date.freq)
    else:
        try:
            freq = pd.infer_freq(series.index)
            future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_periods, freq=freq or 'D')
        except Exception:
            future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_periods, freq='D')

    for i in range(forecast_periods):
        s_idx = len(seasonals) - seasonal_period + (i % seasonal_period)
        s_val = seasonals[s_idx] if s_idx < len(seasonals) else 0
        pred = last_level + last_trend * (i + 1) + s_val
        forecasts.append({
            "date": future_dates[i],
            "predicted": max(0, round(pred, 1)),
            "lower_bound": max(0, round(pred - 1.96 * sigma, 1)),
            "upper_bound": round(pred + 1.96 * sigma, 1),
        })

    return pd.DataFrame(forecasts)


def linear_trend_forecast(series, forecast_periods=7):
    n = len(series)
    x = np.arange(n, dtype=float)
    coeffs = np.polyfit(x, series.values, 1)
    slope, intercept = coeffs

    last_date = series.index[-1]
    try:
        freq = pd.infer_freq(series.index)
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_periods, freq=freq or 'D')
    except Exception:
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_periods, freq='D')

    residuals = series.values - (slope * x + intercept)
    sigma = np.std(residuals) if len(residuals) > 1 else 0

    forecasts = []
    for i in range(forecast_periods):
        pred = slope * (n + i) + intercept
        forecasts.append({
            "date": future_dates[i],
            "predicted": max(0, round(pred, 1)),
            "lower_bound": max(0, round(pred - 1.96 * sigma, 1)),
            "upper_bound": round(pred + 1.96 * sigma, 1),
        })
    return pd.DataFrame(forecasts)


def what_if_demand(base_demand, temperature, is_workday, is_exam_period=False):
    factor = 1.0
    if temperature < 15:
        factor *= 1.08
    elif temperature > 30:
        factor *= 0.92
    if not is_workday:
        factor *= 0.6
    if is_exam_period:
        factor *= 0.85
    return round(base_demand * factor, 1)
