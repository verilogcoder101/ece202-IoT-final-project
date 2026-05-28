import numpy as np
import pandas as pd
from pathlib import Path


def generate_normal_sensor_data(num_steps=1000, seed=7):
    """
    Simulates a smart-room IoT device.

    Sensors:
    - temperature: room temperature in Celsius
    - humidity: percent humidity
    - co2: CO2 ppm
    - motion: binary motion sensor
    - light: light level
    - door_open: binary door sensor
    - occupied: ground-truth occupancy state
    """

    rng = np.random.default_rng(seed)
    timestamps = np.arange(num_steps)

    # Occupancy pattern: several occupied intervals
    occupied = np.zeros(num_steps, dtype=int)
    occupied[100:260] = 1
    occupied[420:620] = 1
    occupied[760:900] = 1

    # Door opens near transitions
    door_open = np.zeros(num_steps, dtype=int)
    transition_points = [95, 100, 255, 260, 415, 420, 615, 620, 755, 760, 895, 900]
    for point in transition_points:
        start = max(0, point)
        end = min(num_steps, point + 5)
        door_open[start:end] = 1

    # Motion mostly follows occupancy, with small sensor noise
    motion = occupied.copy()
    random_motion_noise = rng.random(num_steps) < 0.03
    motion = np.where(random_motion_noise, 1 - motion, motion)

    # Temperature changes slowly and rises slightly when occupied
    daily_pattern = 1.5 * np.sin(2 * np.pi * timestamps / num_steps)
    temperature = 22 + daily_pattern + 0.6 * occupied + rng.normal(0, 0.15, num_steps)

    # Humidity has slow variation
    humidity = 45 + 3 * np.sin(2 * np.pi * timestamps / 350) + rng.normal(0, 0.5, num_steps)

    # CO2 rises when occupied and falls when unoccupied
    co2 = np.zeros(num_steps)
    co2[0] = 430
    for i in range(1, num_steps):
        if occupied[i]:
            co2[i] = co2[i - 1] + rng.normal(1.2, 0.4)
        else:
            co2[i] = co2[i - 1] - rng.normal(0.8, 0.3)

        co2[i] = np.clip(co2[i], 400, 900)

    # Light is usually higher when occupied
    light = 120 + 450 * occupied + rng.normal(0, 35, num_steps)
    light = np.clip(light, 0, 800)

    df = pd.DataFrame({
        "timestamp": timestamps,
        "temperature": temperature,
        "humidity": humidity,
        "co2": co2,
        "motion": motion,
        "light": light,
        "door_open": door_open,
        "occupied": occupied,
        "attack_label": "normal"
    })

    return df


def main():
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    df = generate_normal_sensor_data()
    output_path = output_dir / "normal_sensor_log.csv"
    df.to_csv(output_path, index=False)

    print(f"Generated normal sensor data: {output_path}")
    print(df.head())


if __name__ == "__main__":
    main()