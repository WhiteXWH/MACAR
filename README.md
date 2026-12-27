The dataset and code for paper "Exploring ChatGPT’s Potential in Java API Method Recommendation: An Empirical Study".

## Updates & Bug Fixes

Following community reproduction feedback (Issues #1–#3), we fixed the following implementation bugs in the repository:

1. **Standard `MAP@K` evaluation (`util/dataProcess.py`)**: Rewrote `Tool.evaluate_` to iterate predictions in ascending rank order with strictly monotonic effective ranks (`1..10`), independent per-cutoff hit counters (`K = 3, 5, 10`), and deduplicated normalized ground truth.
2. **Strict same-class constructor matching (`util/dataProcess.py`)**: Replaced the `"init" in method` substring check and `.isupper()` check in `Tool.check_constructor` with strict same-class constructor normalization (`Tool.normalize_constructor`) across `Class.Class`, `Class.<init>`, and `Class.__init__`.
3. **Pipeline & prompt fixes (`MACAR.py`, `util/apiRecommendAgent.py`, `requirements.txt`, `README.md`)**: Fixed `--agent1_answer_dir` list-to-string conversion in `MACAR.py`, two-pass fenced code extraction in `Agent2StructCoT.get_java_code`, `Agent3` format spacing, `Agent1` non-overlapping few-shot example, `pyyaml` dependency naming, and `README.md` command paths.

Re-evaluating the archived raw outputs with the fixed evaluator confirms that `Success Rate` and `MRR` are essentially unchanged, `MAP@10` adjusts slightly under strict rank-ordered calculation, and the paper's core conclusions remain consistent.

### Re-evaluated Results (Original Paper vs. Fixed Evaluator)

All fixed scores below are computed on the archived raw JSON outputs under `result/` using the fixed `Tool.evaluate_` (every record satisfies `0 <= SR/MRR/MAP <= 1.0` and ground-truth order invariance).

#### RQ1: APIBENCH-Q (Table 1)

| Prompt | Temp | `SR@10` (Orig → Fixed) | `MRR@10` (Orig → Fixed) | `MAP@3 / 5 / 10` (Orig → Fixed) |
| :---: | :---: | :---: | :---: | :---: |
| P1 | `0.0` | `0.410 → 0.388` | `0.320 → 0.302` | `0.223/0.231/0.236 → 0.209/0.217/0.222` |
| P1 | `0.5` | `0.416 → 0.389` | `0.321 → 0.295` | `0.218/0.228/0.233 → 0.203/0.212/0.217` |
| P1 | `1.0` | `0.407 → 0.397` | `0.299 → 0.290` | `0.205/0.214/0.221 → 0.199/0.208/0.214` |
| P1 | `1.5` | `0.302 → 0.283` | `0.226 → 0.211` | `0.152/0.156/0.162 → 0.142/0.147/0.151` |
| P1 | `2.0` | `0.095 → 0.086` | `0.086 → 0.078` | `0.059/0.060/0.061 → 0.054/0.054/0.054` |
| **P1 Avg** | — | `0.322 → 0.309` | `0.248 → 0.235` | `0.169/0.176/0.180 → 0.161/0.168/0.172` |
| P2 | `0.0` | `0.482 → 0.482` | `0.362 → 0.358` | `0.255/0.272/0.274 → 0.250/0.262/0.269` |
| P2 | `0.5` | `0.487 → 0.488` | `0.358 → 0.359` | `0.249/0.265/0.269 → 0.249/0.261/0.269` |
| P2 | `2.0` | `0.249 → 0.234` | `0.204 → 0.189` | `0.138/0.143/0.143 → 0.130/0.133/0.134` |

*Note*: Original raw outputs for `P2` at `T=1.0` and `T=1.5` were lost.

#### RQ1: New Benchmark (Table 2, 2-run average)

| Prompt | Temp | `SR@10` (Orig → Fixed) | `MRR@10` (Orig → Fixed) | `MAP@3 / 5 / 10` (Orig → Fixed) |
| :---: | :---: | :---: | :---: | :---: |
| P1 | `0.0` | `0.221 → 0.227` | `0.140 → 0.146` | `0.071/0.079/0.083 → 0.073/0.080/0.085` |
| P1 | `0.5` | `0.224 → 0.230` | `0.153 → 0.157` | `0.081/0.088/0.091 → 0.083/0.089/0.093` |
| P1 | `1.0` | `0.160 → 0.169` | `0.107 → 0.115` | `0.062/0.066/0.069 → 0.066/0.069/0.073` |
| P1 | `1.5` | `0.145 → 0.145` | `0.088 → 0.088` | `0.049/0.053/0.056 → 0.046/0.051/0.054` |
| P1 | `2.0` | `0.169 → 0.169` | `0.109 → 0.109` | `0.062/0.067/0.070 → 0.060/0.064/0.068` |
| **P1 Avg** | — | `0.184 → 0.188` | `0.120 → 0.123` | `0.065/0.070/0.074 → 0.066/0.071/0.075` |
| **P2** | **`0.0`** | **`0.296 → 0.299`** | **`0.187 → 0.197`** | **`0.100/0.108/0.115 → 0.106/0.113/0.121`** |
| P2 | `0.5` | `0.291 → 0.291` | `0.190 → 0.190` | `0.110/0.116/0.121 → 0.107/0.113/0.118` |
| P2 | `1.0` | `0.276 → 0.276` | `0.185 → 0.185` | `0.101/0.110/0.116 → 0.100/0.109/0.114` |
| P2 | `1.5` | `0.253 → 0.259` | `0.169 → 0.173` | `0.097/0.103/0.110 → 0.095/0.101/0.108` |
| P2 | `2.0` | `0.279 → 0.279` | `0.177 → 0.177` | `0.099/0.106/0.111 → 0.098/0.105/0.110` |
| **P2 Avg** | — | `0.281 → 0.281` | `0.183 → 0.184` | `0.103/0.110/0.116 → 0.101/0.108/0.114` |

#### RQ2: APIBENCH-Q Baseline Comparison (Table 3)

| Method | `SR@3/5/10` (Orig → Fixed) | `MRR@3/5/10` (Orig → Fixed) | `MAP@3/5/10` (Orig → Fixed) |
| :--- | :---: | :---: | :---: |
| `BIKER` (`N=6,563`) | `0.286/0.337/0.398 → 0.250/0.313/0.398` | `0.193/0.202/0.210 → 0.184/0.198/0.210` | `0.136/0.145/0.152 → 0.128/0.141/0.152` |
| `ChatGPT` (`P2, T=0.0`, `N=6,562`) | `0.409/0.444/0.482 → 0.403/0.441/0.482` | `0.348/0.357/0.362 → 0.344/0.352/0.358` | `0.255/0.272/0.274 → 0.250/0.262/0.269` |

*Note*: `BIKER`'s `TOP10` matches Table 3 identically (`0.398 / 0.210 / 0.152`); original `TOP3`/`TOP5` were slightly higher due to a 0-based off-by-one cutoff (`Rank <= 4` and `Rank <= 6`).

#### RQ4: GPT-4 & MACAR (Table 5)

| Dataset | Method | `SR@3/5/10` (Orig → Fixed) | `MRR@3/5/10` (Orig → Fixed) | `MAP@3/5/10` (Orig → Fixed) |
| :--- | :--- | :---: | :---: | :---: |
| APIBENCH-Q | `GPT-3.5` (`RQ1 P2 T=0.0`) | `0.409/0.444/0.482 → 0.403/0.441/0.482` | `0.348/0.357/0.362 → 0.344/0.352/0.358` | `0.255/0.272/0.274 → 0.250/0.262/0.269` |
| APIBENCH-Q | `GPT-4` (`MACAR NaiveApi`) | `0.458/0.522/0.593 → 0.461/0.522/0.593` | `0.384/0.398/0.408 → 0.384/0.398/0.408` | `0.305/0.324/0.337 → 0.287/0.307/0.322` |
| APIBENCH-Q | `MACAR(GPT-4)` (`Answer`) | `0.454/0.530/0.613 → 0.454/0.531/0.614` | `0.369/0.386/0.398 → 0.369/0.387/0.398` | `0.297/0.320/0.335 → 0.280/0.304/0.320` |
| New Benchmark | `GPT-3.5` (`MACAR NaiveApi`) | `0.212/0.246/0.296 → 0.224/0.256/0.285` | `0.172/0.181/0.187 → 0.178/0.185/0.189` | `0.100/0.108/0.115 → 0.103/0.109/0.114` |
| New Benchmark | `MACAR(GPT-3.5)` (`Answer`) | `0.234/0.263/0.310 → 0.238/0.256/0.297` | `0.176/0.187/0.193 → 0.184/0.188/0.193` | `0.103/0.115/0.123 → 0.102/0.108/0.114` |
| New Benchmark | `GPT-4` (`MACAR NaiveApi`) | `0.237/0.273/0.331 → 0.247/0.294/0.358` | `0.190/0.199/0.207 → 0.192/0.202/0.211` | `0.122/0.130/0.140 → 0.108/0.118/0.131` |
| New Benchmark | `MACAR(GPT-4)` (`Answer`) | `0.256/0.295/0.360 → 0.276/0.337/0.384` | `0.201/0.211/0.219 → 0.203/0.216/0.222` | `0.124/0.135/0.146 → 0.113/0.124/0.138` |

**Summary of Impact on Conclusions:**
- **RQ1**: `P2` consistently outperforms `P1`, lower temperatures (`0.0`/`0.5`) outperform `2.0`, and `P2` at `T=0.0` now ranks #1 across `SR@10`, `MRR@10`, and `MAP@10` on New Benchmark.
- **RQ2**: ChatGPT (`P2, T=0.0`) still outperforms `BIKER` by `+21.0%` (`SR@10`), `+70.5%` (`MRR@10`), and `+76.8%` (`MAP@10`) on APIBENCH-Q, with even larger margins at `TOP3`/`TOP5`.
- **RQ4**: `GPT-4` still outperforms `GPT-3.5` and `MACAR(GPT-3.5)`. On New Benchmark, `MACAR(GPT-4)` outperforms `GPT-4` across all 9 metrics; on APIBENCH-Q, `MACAR(GPT-4)` improves `SR@5`/`SR@10` while slightly trailing in `MRR`/`MAP`. Only `MACAR(GPT-3.5)` vs. `GPT-3.5` on New Benchmark narrows to near parity on `MAP@10` (`0.1142` vs. `0.1139`) while still leading on `SR@10` and `MRR@10`.

### To run the project, please fill your api key into "data/Key.yaml". 

## RQ1

### Evaluation
Running the following command will evaluate ChatGPT online on APIBENCH-Q or New Benchmark,
with ranging from 0 to 2.0, and generate answer samples in .json format in "result/RQ1".
``` bash       
python naive_recommend.py --prompt_type 2 --model gpt-3.5-turbo-0125 --dataset data/New-Benchmark.json --output_dir result/RQ1
```

### Calculate the result
``` bash
python RQ1_calculate.py --answer_dir result/RQ1
```

## MACAR
### Evaluation
The default temperature of all agents is 0.
``` bash
python MACAR.py --model gpt-3.5-turbo-0125 --dataset data/APIBENCH-Q.json --output_dir result/MACAR 
```
Besides, you can use the results obtained from RQ1 as recommend list1, as shown below:
``` bash
python MACAR.py --model gpt-3.5-turbo-0125 --dataset data/APIBENCH-Q.json --output_dir result/MACAR --agent1_answer_dir result/RQ1/P2-tem=0.0-APIBENCH-Q.json
``` 
### Calculate the result
Running the following command will calculate the results and generate failure samples that ChatGPT could not solve in "result/fail_sample". 
<br> Please enter the results path you want to evaluate after "**--answer_dir**", as shown below.
``` bash        
python MACAR_calculate.py --answer_dir result/MACAR/MACAR(GPT-3.5)-APIBENCH-Q.json --output_dir result/fail_sample
```

<br>

Running the following command will calculate the results of MACAR (GPT-4) and GPT-4 on APIBENCH-Q or New Benchmark failure samples:
<br> Please enter the failure sample path after "**--fail_dir**" and the MACAR path in "**--macar_dir**", as shown below.
``` bash        
python fail_sample_calculate.py --fail_dir result/fail_sample/MACAR(GPT-3.5)-APIBENCH-Q-fail_samples.json --macar_dir result/MACAR/MACAR(GPT-4)-APIBENCH-Q.json
```

## Archived Raw Experiment Outputs

The `result/` directory archives the original raw JSON outputs from our historical experiments (37 files, ~67.0 MB) for transparency and re-evaluation. See [`result/README.md`](result/README.md) for the full file manifest, record counts, and original schema keys:

- `result/RQ1/`: New-Benchmark (2 runs × Prompt 1 & 2 × temperatures `0.0–2.0`, 172 queries each) and APIBENCH-Q (`Prompt 1` at `T=0.0–2.0`; `Prompt 2` at `T=0.0, 0.5, 2.0`).
- `result/RQ2/`: Raw outputs for BIKER on APIBENCH-Q (`BIKER-APIBENCH-Q.json`, 6,563 queries).
- `result/MACAR/`: Raw outputs for GPT-3.5, MACAR (GPT-3.5), GPT-4, and MACAR (GPT-4) on New-Benchmark (2 runs), plus GPT-4 and MACAR (GPT-4) on APIBENCH-Q.

*Note*: Raw outputs for `RQ1` on `APIBENCH-Q` (`Prompt 2` at `T=1.0` and `T=1.5`) were lost, and raw outputs for `BIKER` on New-Benchmark and `MULAREC` on both benchmarks were not present in the local backup and are not included; the incomplete 6,548-query `MACAR(GPT-3.5)` APIBENCH-Q file and derived failure-sample subsets were also omitted.
