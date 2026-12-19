import re

tests = [
    ("Benign", "apple", False),
    ("Benign", "select", False),
    ("Benign", "select a juice from our menu", False),
    ("Synthetic SQL pattern", "SELECT name FROM catalog", True)
]


def original_rule(query):
    return query.lower() == "select"


def refined_rule(query):
    return bool(re.search(r"\bselect\b.+\bfrom\b", query, re.I))


def evaluate(rule):
    results = {"TP": 0, "TN": 0, "FP": 0, "FN": 0}

    for label, query, expected in tests:
        detected = rule(query)

        if detected and expected:
            result = "TP"
        elif not detected and not expected:
            result = "TN"
        elif detected:
            result = "FP"
        else:
            result = "FN"

        results[result] += 1

        print(f"{query}: {result}")

    accuracy = (results["TP"] + results["TN"]) / len(tests)

    print(f"Results: {results}")
    print(f"Accuracy: {accuracy:.1%}")


if __name__ == "__main__":
    print("ORIGINAL RULE")
    evaluate(original_rule)

    print("\nREFINED RULE")
    evaluate(refined_rule)
