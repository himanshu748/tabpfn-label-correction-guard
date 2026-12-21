# Label correction guard

**Would a corrected test set reverse the win?** Covertype retains its accuracy lead through four arbitrary label corrections. Adult is guaranteed only one. The housing improvement is too small for even one correction under the chosen bound.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/guard/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/guard/walkthrough.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [How much of the gain survives an audit?](study.md)

The Covertype gain survives any four corrected labels. Adult survives one. With the stated housing bounds, even one edit could erase the guarantee.

[Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)

![Results](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/guard/result.png)

## How it works

Freeze both sets of predictions. A label change can erase at most two net correct calls. For regression, squared-error differences can move by at most twice the squared range when targets and predictions are bounded in [0, --cap]. Housing uses a hypothetical 5.01 cap. REVIEW means no guarantee, not an observed reversal. This does not cover retraining.

## Run locally

From this directory with Python 3.12, run the following commands.


```bash
python run.py
python run.py --changes 5
```

## Evidence and reproduction

This project uses **existing model runs** from [tabpfn-thinking-compass](https://github.com/himanshu748/tabpfn-thinking-compass). The new contribution is the analysis or decision logic above. No fresh inference is implied. The linked repository contains the model pipeline and data preparation steps. Fresh hosted runs consume allowance. The default demo uses only the Python standard library.

All comparisons use seed 0 and a fixed split per dataset. The reference model is TabPFN-4. Use the upstream benchmark script in off and medium modes. A single split does not establish population gains. The token column uses the published comparison cost.

| Dataset | Mode | Accuracy or RMSE | Seconds | Tokens |
|---|---|---:|---:|---:|
| covertype | off | 0.967625 | 11.8 | 46,227 |
| covertype | medium | 0.96875 | 1252.3 | 1,076,317 |
| adult | off | 0.8768 | 7.2 | 13,226 |
| adult | medium | 0.8774 | 433.4 | 625,121 |
| california-housing | off | 0.362111 | 5.2 | 12,000 |
| california-housing | medium | 0.360873 | 209.5 | 151,742 |

Housing uses RMSE. Both classification datasets use ordinary accuracy. The guard uses squared errors for the housing bound.

[Apache 2.0](LICENSE) covers the project code. Upstream data and models keep their own terms.

## Verify against the source experiment

From this project directory, check out the exact upstream revision and use its outputs directly. For new model calls, follow the [upstream instructions](https://github.com/himanshu748/tabpfn-thinking-compass/tree/61723d3171b9d77bf2206015acae715b4bef7f0e).

```bash
SRC=$(mktemp -d)
git clone https://github.com/himanshu748/tabpfn-thinking-compass.git "$SRC"
git -C "$SRC" checkout --detach 61723d3171b9d77bf2206015acae715b4bef7f0e
python run.py --file "$SRC/results/benchmark_summary.csv"
```

## Offline check

Run `python check.py` from the repository root with Python 3.12. This checks the decision logic with bundled inputs without making model calls.

The [interactive demo](https://himanshu748.github.io/tabpfn-workshop/guard/) is hosted in the shared gallery. This repository contains the standalone project extracted from [the original folder](https://github.com/himanshu748/tabpfn-workshop/tree/main/guard).

## Measure disagreements directly

A corrected label can remove two points of lead if it turns a medium-only win into a loss. If both predictions are wrong and distinct, the maximum loss is one. The script computes the minimum edits for a tie or worse and for a strict reversal, holding predictions fixed.

Run `python paired.py --self-test` with SciPy to exercise the logic on synthetic pairs. For new matched predictions install `tabpfn-client==0.11.6 pandas numpy scikit-learn scipy`, set TABPFN_TOKEN privately and run `python paired.py` to estimate the combined cost on Adult and Covertype. Use `python paired.py --live-cap N` only to authorize hosted inference on both public datasets. N is a combined token estimate ceiling. Actual billing may differ. Each mode uses the same held-out rows and the script prints elapsed time and accuracy.

The bundled aggregate logs cannot recover individual disagreements. No new hosted results are claimed here.
