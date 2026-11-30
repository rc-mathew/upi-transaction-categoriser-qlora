"""Gradio demo: the fine-tuned 4-bit categoriser running on a free 2-vCPU Hugging Face Space."""
import json
import time

import gradio as gr
from huggingface_hub import hf_hub_download
from llama_cpp import Llama

MODEL_REPO = "rc-mathew/upi-transaction-categoriser-qwen2.5-1.5b"
GGUF = "upi-categoriser-q4_k_m.gguf"
# must match src/categoriser/prompt.py in the GitHub repo: the model was trained on exactly this
SYSTEM = ('Categorise an Indian bank statement line. Reply with JSON only: '
          '{"category", "merchant", "channel", "upi_type"}.')

llm = Llama(model_path=hf_hub_download(MODEL_REPO, GGUF), n_ctx=512, n_threads=2, chat_format="chatml", verbose=False)


def categorise(narration, direction):
    t0 = time.perf_counter()
    out = llm.create_chat_completion(
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": f"Narration: {narration.strip()}\nDirection: {direction}"}],
        temperature=0, max_tokens=64)
    text = out["choices"][0]["message"]["content"].strip()
    ms = (time.perf_counter() - t0) * 1000
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        result = {"unparsed_output": text}
    return result, f"{ms:.0f} ms on 2 free CPU cores"


demo = gr.Interface(
    fn=categorise,
    inputs=[gr.Textbox(label="Statement narration", lines=2),
            gr.Radio(["debit", "credit"], value="debit", label="Direction")],
    outputs=[gr.JSON(label="Prediction"), gr.Textbox(label="Latency")],
    title="UPI / bank transaction categoriser (Qwen2.5 1.5B, QLoRA, 4-bit)",
    description="Paste a raw Indian bank statement line. The model returns category, merchant, channel and "
                "UPI type. Runs on CPU only; no data leaves this Space. Synthetic-trained: see the model card for limits.",
    examples=[
        ["UPIOUT/618204417735/q512093847@ybl/Paid via /5814", "debit"],
        ["UPI-SWIGGY-swiggy.upi@axisbank-UTIB0000100-433812094512-PAYMENT FROM PHONE", "debit"],
        ["ACH D- BAJAJ FINANCE LTD-CITI00000000412345", "debit"],
        ["NEFT CR-CITI0000002-ACME ANALYTICS PVT LTD-SALARY NOV 2026-CITIN26330198765", "credit"],
        ["ACH RTN CHRGS 251126 BAJAJ FINANCE", "debit"],
    ],
    flagging_mode="never",
)
demo.launch()
