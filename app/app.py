
import spaces
import torch
import sqlite3
import pandas as pd
import gradio as gr

from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# Locate files relative to app.py
folder = Path(__file__).resolve().parent

base_name = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
lora_name = "Reddy9/tinysql-qwen-lora"

# Select device
if torch.cuda.is_available():
    device = "cuda"
elif torch.backends.mps.is_available():
    device = "mps"
else:
    device = "cpu"

print("Using device:", device)

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained(base_name)

# Load base model
model = AutoModelForCausalLM.from_pretrained(
    base_name,
    dtype=torch.float16
)

# Attach fine-tuned LoRA adapter
model = PeftModel.from_pretrained(model, lora_name)

# Move model to device
model = model.to(device)
model.eval()

# Load database schema
with open(folder / "schema.txt", "r") as file:
    schema = file.read()


@spaces.GPU
def ask_qwen(question):
    prompt = f"{schema}\n\n{question}\n\n Reply with only one SQLite query, no explanation"
    messages = [{"role": "user", "content": prompt}]

    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt",
    ).to(device)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=500,
            do_sample=False
        )

    prompt_length = inputs["input_ids"].shape[1]

    return tokenizer.decode(
        output[0][prompt_length:],
        skip_special_tokens=True
    ).strip()


def run_query(sql):
    if not sql.strip().lower().startswith(("select", "with")):
        raise ValueError("Only read queries are allowed.")

    conn = sqlite3.connect(
        f"file:{folder / 'olist.db'}?mode=ro",
        uri=True
    )

    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchmany(100)
        columns = [c[0] for c in cursor.description]
    finally:
        conn.close()

    return pd.DataFrame(rows, columns=columns)


def answer(question):
    sql = ask_qwen(question)
    sql = sql.replace("```sql", "").replace("```", "").strip()

    try:
        table = run_query(sql)
        return sql, table

    except Exception as e:
        return sql, pd.DataFrame({"Error": [str(e)]})


demo = gr.Interface(
    fn=answer,
    inputs=gr.Textbox(label="Ask a question about the store"),
    outputs=[
        gr.Code(label="Generated SQL", language="sql", wrap_lines=True),
        gr.Dataframe(label="Result")
    ],
    title="TinySQL",
    description="Ask about a Brazilian online store in plain English. A fine-tuned Qwen 1.5B model writes the SQL and runs it. It can make mistakes, so check the SQL.",
    examples=[
        "How many orders were delivered?",
        "How many customers are in each state?",
        "Which customer city has the most orders?"
    ],
    cache_examples=False,
    flagging_mode="never"
)

demo.launch()
