import numpy as np
import pandas as pd


def zscore_anomalies(series, threshold=2.0):
    mean = series.mean()
    std = series.std()
    if std == 0:
        return pd.DataFrame({
            "value": series, "z_score": 0, "is_anomaly": False
        })
    z = (series - mean) / std
    return pd.DataFrame({
        "value": series,
        "z_score": z.round(3),
        "is_anomaly": z.abs() > threshold,
    }, index=series.index)


def rolling_anomaly_detection(series, window=14, threshold=2.0):
    rolling_mean = series.rolling(window=window, min_periods=3).mean()
    rolling_std = series.rolling(window=window, min_periods=3).std()
    rolling_std = rolling_std.replace(0, np.nan).fillna(1)
    z = (series - rolling_mean) / rolling_std
    return pd.DataFrame({
        "date": series.index,
        "value": series.values,
        "expected": rolling_mean.round(1).values,
        "deviation": z.round(3).values,
        "is_anomaly": (z.abs() > threshold).values,
    })


def detect_traffic_anomalies(traffic_df):
    anomalies = []
    if "date" not in traffic_df.columns:
        return pd.DataFrame()
    for metric in ["total_enter", "total_stay"]:
        if metric not in traffic_df.columns:
            continue
        ts = traffic_df.set_index("date")[metric]
        result = rolling_anomaly_detection(ts)
        detected = result[result["is_anomaly"]].copy()
        if not detected.empty:
            detected["metric"] = metric
            anomalies.append(detected)
    if not anomalies:
        return pd.DataFrame()
    return pd.concat(anomalies, ignore_index=True)


def detect_order_anomalies(order_df):
    if "date" not in order_df.columns or "order_count" not in order_df.columns:
        return pd.DataFrame()
    ts = order_df.set_index("date")["order_count"]
    result = rolling_anomaly_detection(ts)
    detected = result[result["is_anomaly"]].copy()
    if not detected.empty:
        detected["metric"] = "order_count"
    return detected
