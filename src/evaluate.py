import pandas as pd
from pathlib import Path
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix


def evaluate_binary_detection(results):
    """
    Evaluates whether the system detected attack vs normal.
    """
    y_true = results["attack_label"] != "normal"
    y_pred = results["any_detector_flag"]

    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1_score": f1_score(y_true, y_pred, zero_division=0),
    }

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()

    metrics.update({
        "true_positives": int(tp),
        "false_positives": int(fp),
        "true_negatives": int(tn),
        "false_negatives": int(fn),
    })

    return metrics


def evaluate_by_attack_type(results):
    """
    Shows how many samples were detected for each attack type.
    """
    attack_summary = []

    for attack_label, group in results.groupby("attack_label"):
        total = len(group)
        detected = int(group["any_detector_flag"].sum())
        detection_rate = detected / total if total > 0 else 0

        attack_summary.append({
            "attack_label": attack_label,
            "total_samples": total,
            "detected_samples": detected,
            "detection_rate": detection_rate,
        })

    return pd.DataFrame(attack_summary)


def main():
    input_path = Path("results/detection_output.csv")
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(
            "Could not find results/detection_output.csv. "
            "Run python src/detectors.py first."
        )

    results = pd.read_csv(input_path)

    metrics = evaluate_binary_detection(results)
    attack_summary = evaluate_by_attack_type(results)

    metrics_path = output_dir / "metrics.txt"
    summary_path = output_dir / "attack_type_summary.csv"

    with open(metrics_path, "w") as f:
        f.write("Binary Detection Metrics\n")
        f.write("========================\n")
        for key, value in metrics.items():
            f.write(f"{key}: {value}\n")

    attack_summary.to_csv(summary_path, index=False)

    print("Binary Detection Metrics")
    print("========================")
    for key, value in metrics.items():
        print(f"{key}: {value}")

    print()
    print("Detection by Attack Type")
    print("========================")
    print(attack_summary)

    print()
    print(f"Saved metrics to: {metrics_path}")
    print(f"Saved attack summary to: {summary_path}")


if __name__ == "__main__":
    main()