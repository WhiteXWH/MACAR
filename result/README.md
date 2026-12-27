# Archived Raw Experiment Outputs

This directory archives the original raw model outputs from the paper *"Exploring ChatGPT's Potential in Java API Method Recommendation: An Empirical Study"* (*JSEP* 2025, DOI: `10.1002/smr.2765`) for transparency and re-evaluation.

All JSON files are preserved in their **original schema** as produced during the experiments (e.g., `answer` / `Answer` / `GPT_answer`, `GroundTruth` / `Ground Truth` / `APIs`, `NaiveApi`, `ExtractApi`, `Code`), without reformatting or modifying predictions.

## Directory Layout (37 JSON files, 67.01 MB total)

### `RQ1/` — Prompt & Temperature Experiments

| Path | Records | Schema Keys | Description |
| :--- | :---: | :--- | :--- |
| `RQ1/New-Benchmark/run1/P{1,2}-tem={0.0,0.5,1.0,1.5,2.0}.json` | 172 × 10 | `query`, `GroundTruth`, `answer` | Run 1 on New-Benchmark (Prompt 1 & 2, T = 0.0–2.0) |
| `RQ1/New-Benchmark/run2/P{1,2}-tem={0.0,0.5,1.0,1.5,2.0}.json` | 172 × 10 | `query`, `GroundTruth`, `answer` | Run 2 on New-Benchmark (Prompt 1 & 2, T = 0.0–2.0) |
| `RQ1/APIBENCH-Q/P1-tem={0.0,0.5,1.0,1.5,2.0}-APIBENCH-Q.json` | 6,562–6,563 × 5 | `APIs`, `GPT_answer`, `Query` | Prompt 1, T = 0.0–2.0 on APIBENCH-Q |
| `RQ1/APIBENCH-Q/P2-tem={0.0,0.5,2.0}-APIBENCH-Q.json` | 6,562 / 6,410 / 6,563 | `APIs`, `GPT_answer`, `Query` | Prompt 2, T = 0.0, 0.5, 2.0 on APIBENCH-Q |

### `RQ2/` — Baseline Comparison (BIKER)

| Path | Records | Schema Keys | Description |
| :--- | :---: | :--- | :--- |
| `RQ2/BIKER-APIBENCH-Q.json` | 6,563 (+ `Result`) | `Query`, `APIs`, `BIKER_answer` | BIKER raw outputs on APIBENCH-Q (`Rank1:...` format) |

### `MACAR/` — RQ4 Multi-Agent & Baseline Comparisons

| Path | Records | Schema Keys | Description |
| :--- | :---: | :--- | :--- |
| `MACAR/New-Benchmark/MACAR(GPT-3.5)-New-Benchmark-run{1,2}.json` | 172 × 2 | `Query`, `GroundTruth`, `Answer`, `NaiveApi`, `ExtractApi`, `Code` | GPT-3.5 (`NaiveApi`) & MACAR (GPT-3.5) (`Answer`), 2 runs |
| `MACAR/New-Benchmark/GPT-4-New-Benchmark-run{1,2}.json` | 172 × 2 | `Query`, `Ground Truth`, `answer` | GPT-4 (Prompt 2, T = 0.0), 2 runs |
| `MACAR/New-Benchmark/MACAR(GPT-4)-New-Benchmark-run{1,2}.json` | 172 × 2 | `Query`, `GroundTruth`, `Answer`, `NaiveApi`, `ExtractApi`, `Code` | GPT-4 (`NaiveApi`) & MACAR (GPT-4) (`Answer`), 2 runs |
| `MACAR/APIBENCH-Q/GPT-4-APIBENCH-Q.json` | 6,563 | `Query`, `Ground Truth`, `answer` | GPT-4 (Prompt 2, T = 0.0) on APIBENCH-Q |
| `MACAR/APIBENCH-Q/MACAR(GPT-4)-APIBENCH-Q.json` | 6,563 | `query`, `GroundTruth`, `Answer`, `NaiveApi`, `ExtractApi` | GPT-4 (`NaiveApi`) & MACAR (GPT-4) (`Answer`) |

## Not Available / Omitted from Archive

The following items are not included in this archive:

- `RQ1` on `APIBENCH-Q` for Prompt 2 at `T = 1.0` and `T = 1.5` (the original raw experiment outputs for these two settings were lost).
- `RQ2` raw outputs for `BIKER` on New-Benchmark and `MULAREC` on both benchmarks (only `BIKER` on APIBENCH-Q was retained in the local backup).
- Incomplete `MACAR(GPT-3.5)` run on `APIBENCH-Q` (6,548 of 6,563 queries) and derived failure-sample subsets (which can be regenerated directly from full outputs via `MACAR_calculate.py`).
