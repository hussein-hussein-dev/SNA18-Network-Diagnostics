import math


TEST_MODELS = {
    "CONNECTIVITY": {
        "causes": [
            "Host unavailable",
            "Routing failure",
            "Link failure"
        ],
        "tests": [
            ("Inspect host route", [0, 1, 0], 1),
            ("Inspect neighbor table", [1, 0, 1], 1),
            ("Check target VM status", [1, 0, 0], 2)
        ]
    },
    "SERVICE": {
        "causes": [
            "Stopped service",
            "Firewall filtering",
            "Application failure"
        ],
        "tests": [
            ("Check service status", [1, 0, 0], 1),
            ("Inspect firewall rules", [0, 1, 0], 2),
            ("Inspect application logs", [0, 0, 1], 2)
        ]
    },
    "ICMP": {
        "causes": [
            "ICMP disabled",
            "Firewall filtering",
            "Transient packet loss"
        ],
        "tests": [
            ("Check ICMP kernel settings", [1, 0, 0], 1),
            ("Inspect firewall rules", [0, 1, 0], 2),
            ("Repeat ICMP probe", [1, 1, 0], 3)
        ]
    }
}


def entropy(probabilities):
    return -sum(
        p * math.log2(p)
        for p in probabilities if p > 0
    )


def rank_tests(category, remaining_causes=None,
               completed_tests=None):

    model = TEST_MODELS.get(category)

    if not model:
        return []

    completed_tests = completed_tests or []

    causes = model["causes"]

    active = [
        i for i, cause in enumerate(causes)
        if remaining_causes is None
        or cause in remaining_causes
    ]

    if len(active) < 2:
        return []

    ranked = []

    for name, outcomes, cost in model["tests"]:

        if name in completed_tests:
            continue

        positive = sum(outcomes[i] for i in active)
        probability = positive / len(active)

        gain = entropy([
            probability,
            1 - probability
        ])

        ranked.append({
            "test": name,
            "information_gain": round(gain, 4),
            "estimated_cost": cost,
            "score": round(gain / cost, 4)
        })

    return sorted(
        [test for test in ranked if test["score"] > 0],
        key=lambda test: test["score"],
        reverse=True
    )
