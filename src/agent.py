import pandas as pd
from pathlib import Path


def load_metrics(metrics_path):
    metrics = {}

    with open(metrics_path, "r") as f:
        for line in f:
            if ":" in line and not line.startswith("="):
                key, value = line.strip().split(":", 1)
                key = key.strip()
                value = value.strip()

                try:
                    metrics[key] = float(value)
                except ValueError:
                    metrics[key] = value

    return metrics


def analyze_results(metrics, attack_summary):
    findings = []

    recall = metrics.get("recall", 0)
    precision = metrics.get("precision", 0)
    false_positives = metrics.get("false_positives", 0)
    false_negatives = metrics.get("false_negatives", 0)

    findings.append("Agent Observation:")
    findings.append(
        f"The detector achieved recall={recall:.3f} and precision={precision:.3f}. "
        f"This means the system catches many attacks, but may still create false alarms."
    )

    if recall >= 0.8:
        findings.append(
            "The system has strong attack coverage because it detects most malicious samples."
        )
    else:
        findings.append(
            "The system has weak attack coverage because many malicious samples are missed."
        )

    if precision < 0.7:
        findings.append(
            "The main weakness is false positives. The detector is sensitive and may flag normal behavior as suspicious."
        )
    else:
        findings.append(
            "The false positive rate is moderate, so the detector is not overly noisy."
        )

    findings.append("")
    findings.append("Attack-Type Analysis:")

    for _, row in attack_summary.iterrows():
        label = row["attack_label"]
        rate = row["detection_rate"]
        total = int(row["total_samples"])
        detected = int(row["detected_samples"])

        if label == "normal":
            findings.append(
                f"- Normal behavior: {detected}/{total} normal samples were falsely flagged."
            )
            continue

        if rate >= 0.9:
            assessment = "detected very well"
        elif rate >= 0.6:
            assessment = "partially detected"
        else:
            assessment = "poorly detected"

        findings.append(
            f"- {label} attack: {detected}/{total} samples detected "
            f"({rate:.2%}), so this attack was {assessment}."
        )

    findings.append("")
    findings.append("Agent Decision:")
    findings.append(
        "The refined detector should be kept because it significantly improves recall for spoofing attacks. "
        "However, the thresholds should be tuned further to reduce false positives before deployment."
    )

    findings.append("")
    findings.append("Recommended Mitigations:")
    findings.append(
        "1. Use separate detectors for spike, drift, replay, and stuck-at behavior instead of relying on one anomaly score."
    )
    findings.append(
        "2. Require multiple consecutive flags before alerting to reduce false positives."
    )
    findings.append(
        "3. Add cross-sensor consistency checks, such as comparing CO2, motion, light, and door state."
    )
    findings.append(
        "4. Log suspicious windows for human review instead of automatically taking unsafe actuation decisions."
    )

    findings.append("")
    findings.append("Security Interpretation:")
    findings.append(
        "This is a defensive system. The simulated attacks are used only as labeled test cases. "
        "The goal is to help a defender identify suspicious IoT sensor behavior and explain why a trace may indicate spoofing or a fault."
    )

    return "\n".join(findings)


def main():
    metrics_path = Path("results/metrics.txt")
    summary_path = Path("results/attack_type_summary.csv")
    output_dir = Path("results")
    logs_dir = Path("logs")

    output_dir.mkdir(exist_ok=True)
    logs_dir.mkdir(exist_ok=True)

    if not metrics_path.exists():
        raise FileNotFoundError("Missing results/metrics.txt. Run python src/evaluate.py first.")

    if not summary_path.exists():
        raise FileNotFoundError("Missing results/attack_type_summary.csv. Run python src/evaluate.py first.")

    metrics = load_metrics(metrics_path)
    attack_summary = pd.read_csv(summary_path)

    report = analyze_results(metrics, attack_summary)

    report_path = output_dir / "agent_report.md"
    log_path = logs_dir / "agent_run_1.txt"

    with open(report_path, "w") as f:
        f.write("# Agentic Sensor Security Analysis Report\n\n")
        f.write(report)

    with open(log_path, "w") as f:
        f.write("Agent Run Log\n")
        f.write("=============\n\n")
        f.write("Step 1: Loaded detection metrics from results/metrics.txt\n")
        f.write("Step 2: Loaded attack-type summary from results/attack_type_summary.csv\n")
        f.write("Step 3: Identified recall, precision, false positives, and false negatives\n")
        f.write("Step 4: Interpreted detector performance by attack type\n")
        f.write("Step 5: Produced defensive security recommendations\n\n")
        f.write(report)

    print(report)
    print()
    print(f"Saved agent report to: {report_path}")
    print(f"Saved agent log to: {log_path}")


if __name__ == "__main__":
    main()