import json
import statistics
from pathlib import Path

def load(name):
    return json.loads(Path(name).read_text())

benchmark = load("final_benchmark.json")
evaluation = load("final_evaluation.json")
adaptive = load("adaptive_evaluation.json")
explanation = load("explanation_evaluation.json")
administrator = load("administrator_baseline.json")

basic = [6.83, 6.39, 6.48, 6.37, 6.23]
full = [24.22, 23.58, 23.54, 23.96, 23.00]

basic_bytes = [1682, 1682, 1616, 1616, 1616]
full_bytes = [11160, 12674, 12620, 12740, 12554]

differences = [f-b for b, f in zip(basic, full)]

mean_difference = statistics.mean(differences)
sd_difference = statistics.stdev(differences)
margin = 2.776 * sd_difference / (5 ** 0.5)

result = {
    "research_question": (
        "Can evidence correlation and information-gain-based "
        "test ranking improve explainable network diagnosis?"
    ),
    "baseline_1": "Manual command execution",
    "baseline_2": "Basic automated diagnostics",
    "proposed_method": (
        "Evidence correlation and adaptive test ranking"
    ),
    "benchmark": {
        "paired_trials": 5,
        "basic_mean_seconds": round(statistics.mean(basic), 2),
        "full_mean_seconds": round(statistics.mean(full), 2),
        "basic_sd_seconds": round(statistics.stdev(basic), 2),
        "full_sd_seconds": round(statistics.stdev(full), 2),
        "mean_extra_seconds": round(mean_difference, 2),
        "paired_difference_95_ci": [
            round(mean_difference-margin, 2),
            round(mean_difference+margin, 2)
        ],
        "exact_sign_test_two_sided_p": 0.0625,
        "basic_mean_bytes": statistics.mean(basic_bytes),
        "full_mean_bytes": statistics.mean(full_bytes),
        "traffic_ratio": round(
            statistics.mean(full_bytes) /
            statistics.mean(basic_bytes), 2
        )
    },
    "fault_evaluation": evaluation,
    "explanation_evaluation": explanation,
    "adaptive_ranking": adaptive,
    "administrator_baseline": administrator,
    "limitations": [
        "Five controlled fault scenarios only.",
        "Five paired healthy benchmark trials.",
        "Benchmark predates final adaptive integration.",
        "Manual baseline measures command execution, not human diagnosis.",
        "Information gain uses modeled probabilities and costs.",
        "Adaptive recommendations do not reduce initial fixed probes.",
        "Network counters may include unrelated traffic.",
        "Explanation specificity is not independently validated accuracy.",
        "The timing confidence interval assumes independent paired differences.",
        "The exact sign test does not reach significance at alpha 0.05."
    ]
}

Path("documentation/research_analysis.json").write_text(
    json.dumps(result, indent=4)
)

print("===== RESEARCH COMPARISON =====")
for key, value in result["benchmark"].items():
    print(f"{key}: {value}")

print("\n===== ADAPTIVE COVERAGE =====")
print("Scenarios:", len(adaptive))
print("Recommendations:", sum(
    bool(x.get("recommended_test")) for x in adaptive
))

print("\n===== RESEARCH ANALYSIS SAVED =====")
