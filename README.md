# UPI Transaction Categoriser (QLoRA)

[![tests](https://github.com/rc-mathew/upi-transaction-categoriser-qlora/actions/workflows/tests.yml/badge.svg)](https://github.com/rc-mathew/upi-transaction-categoriser-qlora/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Model on HF](https://img.shields.io/badge/%F0%9F%A4%97%20Model-Qwen2.5--1.5B%20QLoRA-yellow)](https://huggingface.co/rc-mathew/upi-transaction-categoriser-qwen2.5-1.5b)
[![Dataset on HF](https://img.shields.io/badge/%F0%9F%A4%97%20Dataset-24k%20synthetic-yellow)](https://huggingface.co/datasets/rc-mathew/upi-transaction-narrations-synthetic)
[![GGUF](https://img.shields.io/badge/GGUF-Q4__K__M%20986%20MB-blueviolet)](https://huggingface.co/rc-mathew/upi-transaction-categoriser-qwen2.5-1.5b/tree/main)
[![Ollama](https://img.shields.io/badge/Ollama-laptop%20CPU-black?logo=ollama)](Modelfile)
[![Unsloth](https://img.shields.io/badge/Fine--tuned%20with-Unsloth%20%2B%20TRL-orange)](notebooks/finetune_qlora.ipynb)
[![Kaggle](https://img.shields.io/badge/Trained%20on-Kaggle%20T4-20BEFF?logo=kaggle&logoColor=white)](notebooks/finetune_qlora.ipynb)
[![Macro-F1](https://img.shields.io/badge/macro--F1-0.92-brightgreen)](#results)
[![Cost](https://img.shields.io/badge/inference%20cost-%E2%82%B90-brightgreen)](#results)

> **Status:** complete. Data, test set, baselines, two QLoRA runs, laptop CPU serving and Hugging Face release are done.

A small open model (Qwen2.5 1.5B), fine-tuned with QLoRA, that turns raw Indian bank and UPI
statement lines into structured fields, and runs on a laptop CPU.

```
UPIOUT/618204417735/q512093847@ybl/Paid via /5814   (debit)
→ {"category": "Food & dining", "merchant": null, "channel": "UPI", "upi_type": "P2M"}
```

![Demo: the fine-tuned model categorising five statement lines on a laptop CPU](docs/demo.gif)

*Real time, 4-bit model on an 8 GB laptop CPU via Ollama. The first line shows a known weakness:
on a name-less QR payment it invents a merchant ("/58") instead of returning null.*

**Model:** [rc-mathew/upi-transaction-categoriser-qwen2.5-1.5b](https://huggingface.co/rc-mathew/upi-transaction-categoriser-qwen2.5-1.5b) ·
**Dataset:** [rc-mathew/upi-transaction-narrations-synthetic](https://huggingface.co/datasets/rc-mathew/upi-transaction-narrations-synthetic)

**Why it matters:** lenders score cash flow from categorised transactions when underwriting
(for example through India's Account Aggregator system), and personal-finance apps need the
same categories. A narrow, repetitive task like this is where a small fine-tuned model should
compete with a large hosted LLM on cost, and it keeps transaction data on the bank's own machines.

## Status

| Stage | State |
|---|---|
| Output schema and labelling guide | Done |
| Hand-labelled test set (217 rows) | Done |
| Synthetic training data generator (24k rows) | Done |
| Baselines: TF-IDF + logistic regression, Gemini few-shot | Done |
| QLoRA fine-tune on Kaggle (T4), first run | Done |
| Second run: more varied synthetic merchants, GGUF export | Done |
| 4-bit GGUF on laptop CPU with Ollama: scores and latency | Done |
| Model and dataset on Hugging Face, recorded demo | Done |
| CV, LinkedIn, portfolio site | Next |

## Results

All approaches are scored on the same hand-labelled test set, never on synthetic data.

| Metric | TF-IDF + LR | Gemini 3.5 Flash-Lite (8-shot) | Qwen2.5 1.5B run 1 (GPU) | Qwen2.5 1.5B run 2 (GPU) | **Run 2, 4-bit GGUF on laptop CPU** |
|---|---|---|---|---|---|
| Category macro-F1 (95% CI) | 0.87 (0.82–0.91) | 0.95 (0.92–0.97) | 0.92 (0.88–0.95) | 0.93 (0.89–0.96) | **0.92 (0.88–0.95)** |
| Real bank layouts (35 rows): correct / macro-F1 | 30 / 0.85 | 25 / 0.60 | 31 / 0.74 | — / 0.84 | **29 / 0.68** |
| Macro-F1, merchants unseen in training | 0.71 | 0.96 | 0.82 | 0.82 | **0.85** |
| Merchant name, exact / lenient match | 0.65 / 0.65 | 0.87 / 0.93 | 0.86 / 0.89 | 0.83 / 0.90 | **0.78 / 0.87** |
| JSON validity | 1.00 | 1.00 | 1.00 | 1.00 | **0.995** (1 of 217) |
| Latency per transaction (median) | 0.2 ms | 1.4 s (p95 5.2 s), API | — | — | **3.7 s** (p95 4.0 s), 8 GB laptop CPU |
| Cost and data location | free, local | ~930 input + 30 output tokens per transaction, data sent to Google | — | — | **₹0, data never leaves the machine** |

TF-IDF is shown trained on the run 2 training data, so both use the same data.

**On the laptop.** The run 2 model, quantised to 4-bit (986 MB) and served with Ollama, keeps its
overall score (0.92) and unseen-merchant score (0.85) but loses a little on merchant names and on
the real-layout slice (29 of 35 correct; one output used a channel value outside the schema). The
real-layout slice is so small that one row moves its macro-F1 by several points, which is why the
row count is shown too: 25 (Gemini) to 31 (run 1 on GPU) correct is a spread of a few rows, not a
proven ranking. At 3.7 s per transaction on a laptop CPU, 1,000 transactions take about an hour,
which suits overnight batch categorisation, not real-time use.

**Run 2** kept the same settings but made 35% of training merchants invented local businesses
(about 5,500 distinct merchants), so the model learns to copy names it has never seen. That lifted
the real-layout score from 0.74 to 0.84, now level with TF-IDF and well ahead of Gemini, with the
overall score unchanged within noise. Exact merchant match dipped while lenient match rose: the model
now copies more of the name (e.g. "Lenskart Solutions" for "Lenskart").

**First fine-tuning run** (rank 16, learning rate 2e-4, 1 epoch, 33 minutes on one T4).

- Overall, the fine-tuned 1.5B model (0.92) is close to Gemini: their confidence intervals overlap,
  so the gap is not clearly real at 217 rows. It is well ahead of TF-IDF (0.85).
- On real Federal Bank lines it beats Gemini (0.74 vs 0.60) but trails TF-IDF (0.85). Many of these
  lines carry no merchant name, only a merchant category code (MCC).
- It is weakest on merchants it never saw: it sometimes garbles their names (e.g. "Kuvera" became
  "Kuvvara MF") or picks the wrong category.
- Validation loss on held-out synthetic rows fell to 0.0008, so the model has learned the synthetic
  templates almost perfectly. The remaining errors come from the gap between synthetic and real
  narrations, which points to more varied training data rather than longer training.
- No sign of forgetting: three unrelated questions got the same answers before and after training.

The real-layout slice is only 35 rows, so treat those differences as signals, not proven results.

## Data

**Output schema** ([`src/categoriser/schema.py`](src/categoriser/schema.py)): 20 categories
built for lending (EMIs, credit-card payments, rent, bounce charges kept separate), merchant,
payment channel, and P2M/P2P for UPI. Input is the narration plus debit/credit direction.

**Test set** ([`data/test/test.csv`](data/test/test.csv)), 217 rows, at least 10 per category:

- 35 rows copied from a real Federal Bank statement (`bank_format = federal`), with every name,
  UPI ID, reference and account number replaced. These give the honest `real_layout` score.
- The rest were drafted in the approximate layouts of six other banks, then reviewed.
- 70 rows use merchants that never appear in the training data (`unseen_merchant = 1`).
- Labelling rules, including the MCC rule for name-less UPI lines, are in
  [`docs/labelling_guide.md`](docs/labelling_guide.md).

**Training data** ([`scripts/generate_synthetic.py`](scripts/generate_synthetic.py)): 24,000
synthetic rows, balanced across categories, covering UPI, NACH, NEFT, IMPS, card, ATM and bank
entries in seven bank layouts. Deterministic, so it is regenerated rather than committed. It never
uses a test-set unseen merchant or reproduces a test narration.

No real personal data is stored in this repository.

## Reliability

- **Validate and retry at serving time** ([`src/categoriser/client.py`](src/categoriser/client.py)): every model
  output is checked against the schema; an invalid one is sent back once with the error, and two rules clean
  valid-but-wrong fields (a merchant with no letters becomes null, e.g. the "/58" in the demo; `upi_type` only on UPI).
  The results table above is the raw model, before this layer.
- **15 tests in GitHub Actions** ([`tests/`](tests)): test-set schema and quotas, no leakage of test merchants or
  narrations into the generator, generator determinism, scoring maths, and the retry logic with the model faked.

## How to run

```bash
pip install -r requirements.txt

# training data
python scripts/generate_synthetic.py --n 24000 --out data/synthetic/train.csv
python scripts/build_sft_data.py data/synthetic/train.csv data/synthetic

# baselines
python scripts/tfidf_baseline.py data/synthetic/train.csv data/test/test.csv runs/tfidf.csv
python scripts/gemini_fewshot.py data/test/test.csv runs/gemini.csv --model gemini-3.5-flash-lite   # needs GEMINI_API_KEY

# score any predictions file
cd src && python -m categoriser.evaluate ../data/test/test.csv ../runs/tfidf.csv
```

Laptop CPU serving (needs [Ollama](https://ollama.com) and the GGUF from the notebook saved as
`models/upi-categoriser-q4_k_m.gguf`):

```bash
ollama create upi-categoriser -f Modelfile
python scripts/ollama_predict.py data/test/test.csv runs/qwen_ollama.csv
python scripts/demo.py   # or: python scripts/demo.py "<narration>" debit
```

Fine-tuning: [`notebooks/finetune_qlora.ipynb`](notebooks/finetune_qlora.ipynb), run on Kaggle
with a T4 GPU.

## Repository layout

```
src/categoriser/   schema, prompt format, evaluation
scripts/           data generator, SFT data builder, baselines, test-set checker
data/test/         hand-labelled test set
docs/              labelling guide
notebooks/         Kaggle QLoRA notebook
```

## Limitations

- Most test rows are drafted rather than taken from real statements, because only one real
  account was available. The `real_layout` score is reported separately for that reason.
- Bank layouts other than Federal Bank are approximations.
- Training data is fully synthetic.

Built with AI pair-programming.
