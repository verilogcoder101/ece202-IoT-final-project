import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def plot_sensor_with_attacks(df, sensor_name, output_path):
    """
    Plots one sensor stream and highlights attacked regions.
    """
    plt.figure(figsize=(12, 5))

    plt.plot(df["timestamp"], df[sensor_name], label=sensor_name)

    attack_regions = df[df["attack_label"] != "normal"]

    if not attack_regions.empty:
        plt.scatter(
            attack_regions["timestamp"],
            attack_regions[sensor_name],
            s=12,
            label="attack region"
        )

    plt.xlabel("Time step")
    plt.ylabel(sensor_name)
    plt.title(f"{sensor_name} readings with injected attack regions")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def plot_detection_timeline(results, output_path):
    """
    Plots ground-truth attacks and detector flags over time.
    """
    plt.figure(figsize=(12, 4))

    ground_truth = (results["attack_label"] != "normal").astype(int)
    detector_flag = results["any_detector_flag"].astype(int)

    plt.plot(results["timestamp"], ground_truth, label="ground truth attack")
    plt.plot(results["timestamp"], detector_flag, label="detector flag", alpha=0.8)

    plt.xlabel("Time step")
    plt.ylabel("Attack / Detection")
    plt.title("Ground Truth Attacks vs Detector Flags")
    plt.yticks([0, 1], ["normal", "attack/flag"])
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def plot_attack_detection_rates(summary, output_path):
    """
    Bar chart of detection rate by attack type.
    """
    plt.figure(figsize=(8, 5))

    plt.bar(summary["attack_label"], summary["detection_rate"])

    plt.xlabel("Attack Type")
    plt.ylabel("Detection Rate")
    plt.title("Detection Rate by Attack Type")
    plt.ylim(0, 1.05)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def main():
    data_path = Path("data/attacked_sensor_log.csv")
    results_path = Path("results/detection_output.csv")
    summary_path = Path("results/attack_type_summary.csv")

    output_dir = Path("results/plots")
    output_dir.mkdir(parents=True, exist_ok=True)

    if not data_path.exists():
        raise FileNotFoundError("Missing data/attacked_sensor_log.csv")

    if not results_path.exists():
        raise FileNotFoundError("Missing results/detection_output.csv")

    if not summary_path.exists():
        raise FileNotFoundError("Missing results/attack_type_summary.csv")

    df = pd.read_csv(data_path)
    results = pd.read_csv(results_path)
    summary = pd.read_csv(summary_path)

    plot_sensor_with_attacks(
        df,
        "temperature",
        output_dir / "temperature_attack_plot.png"
    )

    plot_sensor_with_attacks(
        df,
        "co2",
        output_dir / "co2_attack_plot.png"
    )

    plot_sensor_with_attacks(
        df,
        "humidity",
        output_dir / "humidity_attack_plot.png"
    )

    plot_detection_timeline(
        results,
        output_dir / "detection_timeline.png"
    )

    plot_attack_detection_rates(
        summary,
        output_dir / "attack_detection_rates.png"
    )

    print(f"Saved plots to: {output_dir}")
    print("Generated:")
    for path in sorted(output_dir.glob("*.png")):
        print(f"  {path}")


if __name__ == "__main__":
    main()