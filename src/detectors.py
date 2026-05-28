import pandas as pd
import numpy as np
from pathlib import Path


def detect_temperature_spike(df, threshold=3.0, expansion_window=10):
    """
    Flags sudden temperature jumps using rate of change.

    A spike attack may only create a large difference at the beginning and end
    of the attack window. To better mark the full suspicious region, this
    detector expands the flag around sudden jumps.
    """
    temp_diff = df["temperature"].diff().abs()
    jump_flags = temp_diff > threshold

    expanded_flags = jump_flags.copy()

    for idx in np.where(jump_flags)[0]:
        start = max(0, idx - expansion_window)
        end = min(len(df), idx + expansion_window + 1)
        expanded_flags.iloc[start:end] = True

    return expanded_flags


def detect_co2_drift(df, short_window=20, long_window=120, threshold=45):
    """
    Flags slow CO2 drift by comparing a short-term average to a long-term baseline.

    Slow drift is hard to catch with single-point thresholding because each step
    can look normal. Comparing short-window behavior against a longer baseline
    makes gradual spoofing easier to detect.
    """
    short_mean = df["co2"].rolling(window=short_window, min_periods=1).mean()
    long_mean = df["co2"].rolling(window=long_window, min_periods=1).mean()

    drift_score = (short_mean - long_mean).abs()

    return drift_score > threshold


def detect_stuck_humidity(df, window=20, threshold=0.01):
    """
    Flags when humidity stays almost exactly constant for too long.
    """
    rolling_std = df["humidity"].rolling(window=window, min_periods=window).std()
    return rolling_std < threshold


def detect_replay(df, window=10):
    """
    Detects repeated sensor windows.
    This is a simple replay detector that checks whether a recent sensor pattern
    appeared earlier in the trace.
    """
    sensor_cols = ["temperature", "humidity", "co2", "motion", "light", "door_open"]

    flags = np.zeros(len(df), dtype=bool)
    seen_windows = {}

    rounded = df[sensor_cols].round(2)

    for i in range(0, len(df) - window):
        window_tuple = tuple(rounded.iloc[i:i + window].to_numpy().flatten())

        if window_tuple in seen_windows:
            flags[i:i + window] = True
        else:
            seen_windows[window_tuple] = i

    return pd.Series(flags, index=df.index)


def run_all_detectors(df):
    """
    Runs all detector tools and combines their outputs.
    """
    results = pd.DataFrame()
    results["timestamp"] = df["timestamp"]
    results["attack_label"] = df["attack_label"]

    results["temp_spike_detector"] = detect_temperature_spike(df)
    results["co2_drift_detector"] = detect_co2_drift(df)
    results["stuck_humidity_detector"] = detect_stuck_humidity(df)
    results["replay_detector"] = detect_replay(df)

    detector_cols = [
        "temp_spike_detector",
        "co2_drift_detector",
        "stuck_humidity_detector",
        "replay_detector",
    ]

    results["any_detector_flag"] = results[detector_cols].any(axis=1)

    return results


def main():
    input_path = Path("data/attacked_sensor_log.csv")
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(
            "Could not find data/attacked_sensor_log.csv. "
            "Run python src/inject_attacks.py first."
        )

    df = pd.read_csv(input_path)
    detection_results = run_all_detectors(df)

    output_path = output_dir / "detection_output.csv"
    detection_results.to_csv(output_path, index=False)

    print(f"Saved detection results to: {output_path}")
    print()
    print("Detector flag counts:")
    print(detection_results[
        [
            "temp_spike_detector",
            "co2_drift_detector",
            "stuck_humidity_detector",
            "replay_detector",
            "any_detector_flag",
        ]
    ].sum())


if __name__ == "__main__":
    main()