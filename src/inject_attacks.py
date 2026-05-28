import numpy as np
import pandas as pd
from pathlib import Path


def inject_spike_attack(df, start=180, duration=20):
    """
    Sudden unrealistic jump in temperature.
    This models a spoofing/fault event that creates a large short-term anomaly.
    """
    attacked = df.copy()
    end = start + duration

    attacked.loc[start:end, "temperature"] += 8.0
    attacked.loc[start:end, "attack_label"] = "spike"

    return attacked


def inject_drift_attack(df, start=450, duration=120):
    """
    Slow sensor drift in CO2.
    This is harder than a spike because each individual step may look reasonable.
    """
    attacked = df.copy()
    end = start + duration

    drift = np.linspace(0, 250, duration + 1)
    attacked.loc[start:end, "co2"] += drift
    attacked.loc[start:end, "attack_label"] = "drift"

    return attacked


def inject_replay_attack(df, source_start=100, target_start=760, duration=80):
    """
    Replays old valid-looking sensor readings at a later time.
    This can fool simple range checks because the values are realistic.
    """
    attacked = df.copy()

    source_end = source_start + duration
    target_end = target_start + duration

    replay_columns = ["temperature", "humidity", "co2", "motion", "light", "door_open"]

    attacked.loc[target_start:target_end, replay_columns] = (
        attacked.loc[source_start:source_end, replay_columns].values
    )

    attacked.loc[target_start:target_end, "attack_label"] = "replay"

    return attacked


def inject_stuck_attack(df, start=620, duration=80):
    """
    Sensor freezes at one value.
    This models a stuck-at fault or a spoofed constant reading.
    """
    attacked = df.copy()
    end = start + duration

    stuck_value = attacked.loc[start, "humidity"]
    attacked.loc[start:end, "humidity"] = stuck_value
    attacked.loc[start:end, "attack_label"] = "stuck"

    return attacked


def create_combined_attack_dataset(df):
    """
    Creates one dataset with multiple non-overlapping attacks.
    """
    attacked = df.copy()

    attacked = inject_spike_attack(attacked, start=180, duration=20)
    attacked = inject_drift_attack(attacked, start=450, duration=120)
    attacked = inject_stuck_attack(attacked, start=620, duration=80)
    attacked = inject_replay_attack(attacked, source_start=100, target_start=760, duration=80)

    return attacked


def main():
    input_path = Path("data/normal_sensor_log.csv")
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(
            "Could not find data/normal_sensor_log.csv. "
            "Run python src/generate_data.py first."
        )

    normal_df = pd.read_csv(input_path)
    attacked_df = create_combined_attack_dataset(normal_df)

    output_path = output_dir / "attacked_sensor_log.csv"
    attacked_df.to_csv(output_path, index=False)

    print(f"Generated attacked sensor data: {output_path}")
    print(attacked_df["attack_label"].value_counts())


if __name__ == "__main__":
    main()