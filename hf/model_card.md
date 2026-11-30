---
license: apache-2.0
base_model: Qwen/Qwen2.5-1.5B-Instruct
language:
  - en
tags:
  - gguf
  - qlora
  - unsloth
  - fintech
  - transaction-categorisation
  - upi
pipeline_tag: text-generation
datasets:
  - rc-mathew/upi-transaction-narrations-synthetic
---

# UPI transaction categoriser: Qwen2.5 1.5B, QLoRA, 4-bit GGUF

Turns a raw Indian bank or UPI statement line into structured fields, on a laptop CPU.

![Demo on a laptop CPU](https://raw.githubusercontent.com/rc-mathew/upi-transaction-categoriser-qlora/main/docs/demo.gif)

```
Input:  UPIOUT/618204417735/q512093847@ybl/Paid via /5814   (debit)
Output: {"category": "Food & dining", "merchant": null, "channel": "UPI", "upi_type": "P2M"}
```

- **Categories (20):** built for cash-flow underwriting: salary, EMIs, credit-card payments, rent,
  insurance and bounce charges are kept separate from everyday spending.
- **Fields:** category, merchant (null for people, cash and bank entries), channel (UPI, NEFT, IMPS,
  RTGS, NACH, CARD, ATM, CHEQUE, INTERNAL, OTHER), and P2M/P2P for UPI.
- **File:** `upi-categoriser-q4_k_m.gguf` (986 MB, Q4_K_M) plus an Ollama `Modelfile`.
- **Code, data generator and evaluation:**
  [github.com/rc-mathew/upi-transaction-categoriser-qlora](https://github.com/rc-mathew/upi-transaction-categoriser-qlora)

## Results

All scored on the same 217-row hand-labelled test set, never on synthetic data.

| Metric | TF-IDF + LR | Gemini 3.5 Flash-Lite (8-shot) | **This model, 4-bit on laptop CPU** |
|---|---|---|---|
| Category macro-F1 (95% CI) | 0.87 (0.82–0.91) | 0.95 (0.92–0.97) | **0.92 (0.88–0.95)** |
| Real bank layouts, 35 rows: correct | 30 | 25 | **29** |
| Macro-F1, merchants unseen in training | 0.71 | 0.96 | **0.85** |
| Merchant name, exact / lenient match | 0.65 / 0.65 | 0.87 / 0.93 | **0.78 / 0.87** |
| JSON validity | 1.00 | 1.00 | **0.995** |
| Median latency per transaction | 0.2 ms | 1.4 s (API) | **3.7 s** (8 GB laptop CPU) |
| Data leaves the machine | no | yes | **no** |

Close to a hosted LLM overall, better on real Federal Bank layouts (where many UPI lines carry only a
merchant category code), weaker on merchant names it never saw, at no API cost and with no data sent out.
The real-layout slice is 35 rows, so differences of a few rows there are signals, not proven rankings.

## Use with Ollama

```bash
ollama create upi-categoriser -f Modelfile
ollama run upi-categoriser "Narration: ACH D- BAJAJ FINANCE LTD-CITI00000000412345
Direction: debit"
```

The model expects exactly this prompt: the system message in the `Modelfile`, then
`Narration: <text>` and `Direction: debit|credit` on two lines.

## Training

- Base: Qwen2.5-1.5B-Instruct (4-bit), QLoRA via Unsloth + TRL on one Kaggle T4, about 35 minutes.
- LoRA rank 16, alpha 32, all attention and MLP projections (18.5M trainable parameters, 1.2%);
  learning rate 2e-4, cosine schedule, 1 epoch, batch 32; loss on the JSON answer only.
- Data: 22,800 synthetic narrations (1,200 held out for validation) in seven bank layouts, balanced
  across categories, with 35% invented local merchants so the model learns to copy unseen names.
- No sign of forgetting on three unrelated questions before and after training (checked in run 1).

## Limitations

- Trained only on synthetic data. Bank layouts other than Federal Bank are approximations.
- Most test rows were drafted rather than copied from real statements; only 35 are real layouts.
- Misnames or miscategorises some merchants it never saw; the 4-bit model occasionally produces a
  value outside the schema (1 of 217), so validate outputs before use.
- 3.7 s per transaction on CPU suits batch jobs, not real-time use.
- A portfolio project, not a production credit-decision tool.
