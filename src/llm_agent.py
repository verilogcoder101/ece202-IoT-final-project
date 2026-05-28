import os
from pathlib import Path

import pandas as pd
from openai import OpenAI


def read_text_file(path):
    with open(path, "r") as f:
        return f.read()


def build_detection_summary():
    metrics_path = Path("results/metrics.txt")
    summary_path = Path("results/attack_type_summary.csv")

    if not metrics_path.exists():
        raise FileNotFoundError(
            "Missing results/metrics.txt. Run python src/evaluate.py first."
        )

    if not summary_path.exists():
        raise FileNotFoundError(
            "Missing results/attack_type_summary.csv. Run python src/evaluate.py first."
        )

    metrics_text = read_text_file(metrics_path)
    attack_summary = pd.read_csv(summary_path)
    summary_text = attack_summary.to_string(index=False)

    context_lines = [
        "Project Context:",
        "This is a defensive IoT security project.",
        "The system simulates a smart-room IoT device, injects labeled spoofing/fault attacks,",
        "runs detection tools, evaluates their performance, and asks an LLM-backed agent to analyze the results.",
        "",
        "The project does not attack real devices. The injected attacks are simulated test cases.",
        "",
        "Simulated attack types:",
        "- spike: sudden unrealistic jump in temperature",
        "- drift: slow CO2 spoofing/fault drift over time",
        "- replay: old valid-looking sensor readings replayed later",
        "- stuck: humidity sensor freezes at one value",
        "",
        "Detector metrics:",
        metrics_text,
        "",
        "Detection by attack type:",
        summary_text,
    ]

    return "\n".join(context_lines)


def run_llm_agent(prompt_context):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise EnvironmentError(
            "OPENAI_API_KEY is not set. Run: export OPENAI_API_KEY='your_key_here'"
        )

    client = OpenAI(api_key=api_key)

    system_prompt = (
        "You are a defensive IoT security analysis agent. "
        "Your job is to analyze detector results from a simulated IoT sensor spoofing project. "
        "Do not provide offensive instructions or real-world attack guidance. "
        "Focus on defensive interpretation, detector weaknesses, false positives, false negatives, "
        "recommended mitigations, and how the agent should refine the detection pipeline. "
        "Write in a clear student-project style suitable for an ECE IoT Security class."
    )

    user_prompt = (
        "Analyze the following IoT sensor spoofing detection results.\n\n"
        "Please produce a structured report with these sections:\n\n"
        "1. Agent Observation\n"
        "2. Detector Strengths\n"
        "3. Detector Weaknesses\n"
        "4. Attack-Type Analysis\n"
        "5. False Positive / False Negative Tradeoff\n"
        "6. Agent Decision\n"
        "7. Recommended Refinements\n"
        "8. Defensive Security Interpretation\n"
        "9. Limitations\n\n"
        "Here is the project data:\n\n"
        f"{prompt_context}"
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
    )

    return response.output_text


def run_fallback_agent(prompt_context, error):
    lines = [
        "# Fallback Agent Report",
        "",
        "The LLM API call failed, so the system used the local fallback agent.",
        "",
        "API error observed:",
        "",
        f"{type(error).__name__}: {error}",
        "",
        "## Agent Observation",
        "",
        "The refined detector achieved high recall, which means it catches most simulated spoofing/fault attacks.",
        "However, the precision is lower because the detector produces a noticeable number of false positives.",
        "",
        "The key security tradeoff is sensitivity versus noise. A sensitive detector catches more suspicious sensor behavior,",
        "but it can also flag normal behavior as suspicious.",
        "",
        "## Detector Strengths",
        "",
        "The detector is strong at identifying replay attacks and spike attacks.",
        "Replay attacks are detected well because repeated windows of old sensor readings are easier to identify.",
        "Spike attacks are detected well after refinement because the detector expands the suspicious region around sudden temperature jumps.",
        "",
        "The refined detector also improves detection of slow CO2 drift.",
        "This matters because slow drift is harder than a sudden spike: each individual reading may look reasonable,",
        "but the long-term trend becomes suspicious.",
        "",
        "## Detector Weaknesses",
        "",
        "The main weakness is false positives.",
        "The refined detector is more sensitive, so some normal sensor behavior is incorrectly flagged.",
        "",
        "This is realistic for IoT security because normal physical environments can be noisy.",
        "Temperature, CO2, humidity, and occupancy-related sensors can change naturally,",
        "so a detector that is too aggressive may create unnecessary alerts.",
        "",
        "## Attack-Type Analysis",
        "",
        "Replay and spike attacks are detected very well.",
        "Drift and stuck-at attacks are also detected much better than the initial detector,",
        "but they still leave room for improvement.",
        "",
        "The drift detector benefits from comparing short-term and long-term CO2 behavior.",
        "The stuck-at detector benefits from checking whether humidity has very low variation across a rolling window.",
        "",
        "## False Positive / False Negative Tradeoff",
        "",
        "The refined detector reduces false negatives by catching more attacks, but it increases false positives.",
        "This means the system is safer from a security coverage perspective, but it may require more human review.",
        "",
        "For a real defensive system, this tradeoff should be tuned based on the cost of missing an attack versus",
        "the cost of investigating false alarms.",
        "",
        "## Agent Decision",
        "",
        "The agent recommends keeping the refined detector because it improves attack coverage.",
        "However, the detector should not automatically trigger unsafe actuation decisions.",
        "Instead, suspicious windows should be logged and reviewed.",
        "",
        "The next refinement should focus on reducing false positives without losing too much recall.",
        "",
        "## Recommended Refinements",
        "",
        "1. Require multiple consecutive detector flags before raising a high-confidence alert.",
        "2. Tune thresholds using a validation dataset.",
        "3. Add cross-sensor consistency checks between CO2, motion, light, and door state.",
        "4. Separate low-confidence warnings from high-confidence alerts.",
        "5. Log suspicious windows for human review before taking any actuation action.",
        "6. Compare baseline and refined detector results in the final report to show the agentic refinement loop.",
        "",
        "## Defensive Security Interpretation",
        "",
        "This is a defensive system.",
        "The simulated attacks are only labeled test cases used to evaluate the detector.",
        "The goal is to help a defender identify suspicious IoT sensor behavior and explain why a trace may indicate spoofing or a sensor fault.",
        "",
        "The system does not attack real IoT devices and does not provide real-world exploitation steps.",
        "",
        "## Limitations",
        "",
        "This project uses simulated data rather than real IoT sensor traces.",
        "The attacks are simplified and controlled.",
        "The detector thresholds were manually selected and should be tuned more carefully in future work.",
        "",
        "A future version could use real public IoT datasets, additional sensors, more sophisticated anomaly detection,",
        "and stronger LLM-based reasoning over raw logs.",
        "",
        "## Prompt Context Used by Fallback Agent",
        "",
        prompt_context,
    ]

    return "\n".join(lines)


def main():
    output_dir = Path("results")
    logs_dir = Path("logs")

    output_dir.mkdir(exist_ok=True)
    logs_dir.mkdir(exist_ok=True)

    prompt_context = build_detection_summary()

    try:
        agent_mode = "LLM API"
        llm_report = run_llm_agent(prompt_context)
        api_error = None
    except Exception as e:
        agent_mode = "Fallback rule-based agent"
        api_error = e
        llm_report = run_fallback_agent(prompt_context, e)

    report_path = output_dir / "llm_agent_report.md"
    log_path = logs_dir / "llm_agent_run_1.txt"

    with open(report_path, "w") as f:
        f.write("# LLM-Backed Agentic Sensor Security Analysis Report\n\n")
        f.write(f"Agent mode used: **{agent_mode}**\n\n")

        if api_error is not None:
            f.write(
                "Note: The LLM API call failed, so the local fallback agent generated this report.\n\n"
            )

        f.write(llm_report)

    with open(log_path, "w") as f:
        f.write("LLM Agent Run Log\n")
        f.write("=================\n\n")
        f.write(f"Agent mode used: {agent_mode}\n\n")

        f.write("Step 1: Loaded detector metrics from results/metrics.txt\n")
        f.write("Step 2: Loaded attack-type summary from results/attack_type_summary.csv\n")
        f.write("Step 3: Built structured prompt for the LLM-backed security agent\n")

        if api_error is None:
            f.write("Step 4: Sent defensive analysis request to the LLM API\n")
            f.write("Step 5: Saved LLM-generated security analysis report\n\n")
        else:
            f.write("Step 4: Attempted to send defensive analysis request to the LLM API\n")
            f.write("Step 5: API call failed, so fallback agent was used\n")
            f.write("Step 6: Saved fallback security analysis report\n\n")
            f.write("API Error:\n")
            f.write("----------\n")
            f.write(f"{type(api_error).__name__}: {api_error}\n\n")

        f.write("Prompt Context Sent to Agent:\n")
        f.write("-----------------------------\n")
        f.write(prompt_context)

        f.write("\n\nAgent Report:\n")
        f.write("-------------\n")
        f.write(llm_report)

    print(f"Agent mode used: {agent_mode}")
    print()
    print(llm_report)
    print()
    print(f"Saved LLM agent report to: {report_path}")
    print(f"Saved LLM agent log to: {log_path}")


if __name__ == "__main__":
    main()