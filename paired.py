"""Collect paired outcomes on two public tasks. Without a cap, only request quotes."""
import argparse
import os
import time
import math


def analyze(y, off, medium):
    if not len(y) or len(y) != len(off) or len(y) != len(medium):
        raise ValueError("Require matched, nonempty predictions")
    wins = losses = disputed = 0
    for t, a, b in zip(y, off, medium):
        wins += int(a != t and b == t)
        losses += int(a == t and b != t)
        disputed += int(a != b and a != t and b != t)
    # A medium-only success can flip to an off-only success (damage 2).
    # A disagreement with both wrong can become an off-only success (damage 1).
    lead = wins - losses
    return dict(lead=lead, disagreements=wins+losses+disputed,
                edits_to_erase=max(0, (lead+1)//2),
                edits_to_reverse=0 if lead < 0 else ((lead+2)//2 if wins+disputed else None))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-cap", type=int, help="Combined estimate limit for both tasks")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        result = analyze([1, 2, 3, 4], [0, 0, 3, 4], [1, 2, 0, 4])
        assert result["edits_to_erase"] == 1
        tie = analyze([0], [1], [1])
        assert tie["edits_to_reverse"] is None
        print("Paired checks passed")
        raise SystemExit
    import numpy as np
    import pandas as pd
    import tabpfn_client as client
    from sklearn.datasets import fetch_covtype, fetch_openml
    from sklearn.model_selection import train_test_split

    client.set_access_token(os.environ["TABPFN_TOKEN"])
    tasks = []
    total = 0
    for name, n, m in [("covertype", 120000, 8000), ("adult", 30000, 5000)]:
        if name == "adult":
            bunch = fetch_openml("adult", version=2, as_frame=True)
            X, y = bunch.data, bunch.target.astype(str)
        else:
            bunch = fetch_covtype(as_frame=True, shuffle=True, random_state=0)
            X, y = bunch.data.iloc[:150000], bunch.target.iloc[:150000].astype(int)
        X = X.copy()
        for col in X:
            if isinstance(X[col].dtype, pd.CategoricalDtype):
                X[col] = X[col].astype(object)
            elif X[col].dtype == object:
                X[col] = X[col].replace({"?": np.nan, "": np.nan})
        train, test, labels, truth = train_test_split(
            X, y, train_size=n, test_size=m, random_state=0, stratify=y)
        costs = []
        for op in ("predict", "thinking_fit", "thinking_predict"):
            quote = client.estimate_cost(train, None if op == "thinking_fit" else test,
                model_version="v4", operation=op,
                **({"thinking_effort":"medium"} if op != "predict" else {}))
            cost = float(quote.estimated_cost)
            if not math.isfinite(cost) or cost <= 0:
                raise ValueError("Invalid estimate")
            costs.append(cost)
        total += sum(costs)
        print(name, "estimated tokens off / medium", costs[0], sum(costs[1:]))
        tasks.append((name, train, test, labels, truth))
    print("Total estimate", total)
    if args.live_cap is None or total > args.live_cap:
        raise SystemExit("No fits requested or quote exceeds cap")
    for name, train, test, labels, truth in tasks:
        predictions = []
        for thinking in [False, True]:
            start = time.monotonic()
            model = client.TabPFNClassifier(model_path="v4_default", random_state=0,
                thinking_mode=thinking, thinking_effort="medium" if thinking else None,
                thinking_metric="accuracy", thinking_timeout_s=1800)
            model.fit(train, labels)
            pred = np.asarray(model.predict(test)).reshape(-1)
            print(name, "thinking", thinking, "accuracy", np.mean(pred == truth.to_numpy()),
                  "seconds", time.monotonic()-start)
            predictions.append(pred)
        print(name, analyze(truth.to_numpy(), *predictions))
