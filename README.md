The dataset and code for paper "Exploring ChatGPT’s Potential in Java API Method Recommendation: An Empirical Study".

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

## Updates & Bug Fixes

Following community reproduction feedback (Issues #1–#3), we fixed the following implementation bugs in the repository:

1. **Standard `MAP@K` evaluation (`util/dataProcess.py`)**: Rewrote `Tool.evaluate_` to iterate predictions in ascending rank order with strictly monotonic effective ranks (`1..10`), independent per-cutoff hit counters (`K = 3, 5, 10`), and deduplicated normalized ground truth.
2. **Strict same-class constructor matching (`util/dataProcess.py`)**: Replaced the `"init" in method` substring check and `.isupper()` check in `Tool.check_constructor` with strict same-class constructor normalization (`Tool.normalize_constructor`) across `Class.Class`, `Class.<init>`, and `Class.__init__`.
3. **Pipeline & prompt fixes (`MACAR.py`, `util/apiRecommendAgent.py`, `requirements.txt`, `README.md`)**: Fixed `--agent1_answer_dir` list-to-string conversion in `MACAR.py`, two-pass fenced code extraction in `Agent2StructCoT.get_java_code`, `Agent3` format spacing, `Agent1` non-overlapping few-shot example, `pyyaml` dependency naming, and `README.md` command paths.

Re-evaluating the archived raw outputs with the fixed evaluator confirms that `Success Rate` and `MRR` are essentially unchanged, `MAP@10` adjusts slightly under strict rank-ordered calculation, and the paper's core conclusions remain consistent.
