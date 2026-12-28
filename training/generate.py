from grader import run_sql, get_schema
from dotenv import load_dotenv
from anthropic import Anthropic
import os
import json


load_dotenv()
client = Anthropic(max_retries=5)
def ask_for_pairs(topic,difficulty):
    data = f"""
Database schema:
{get_schema()}

Topic: {topic}
Difficulty: {difficulty}

Generate exactly 20 different natural-language questions and their corresponding SQLite SQL queries about this topic.

Difficulty levels:
- easy = one table
- medium = a JOIN or GROUP BY
- hard = several JOINs, subqueries or date math

Follow these rules:
1. Always include the count or total column next to the answer.
2. Column aliases must be in English. Only product category values stay in Portuguese.
3. Missing dates are represented by an empty string ('').
4. Filter delivered orders using order_status = 'delivered'.

Requirements:
- Use only tables and columns available in the provided schema.
- Generate valid SQLite queries.
- Make the questions diverse and avoid repeating the same query pattern.
- Ensure each SQL query answers its corresponding question.

Return only a valid JSON list. Each item must contain exactly two keys:
- "question": the natural-language question.
- "sql": the corresponding SQL query.

Do not include Markdown code fences, explanations, or any text outside the JSON list.
"""
    response = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens=16000,
        messages=[{"role": "user", "content": data}]
    )
    for block in response.content:
        if block.type == "text":
            text = block.text
            text = text.replace("```json", "")
            text = text.replace("```", "")
            text = text.strip()
            return json.loads(text,strict=False)
    return []

topics = [
    "payments",
    "orders",
    "delivery times",
    "customers",
    "sellers",
    "products",
    "categories",
    "reviews",
    "revenue by month",
    "freight",
    "payment installments",
    "late deliveries",
    "customer cities",
    "seller states",
    "review scores by category",
    "orders by weekday",
    "top products",
    "repeat customers",
    "order status counts",
    "product weight and size",
    "delivery estimate vs actual",
    "monthly order growth",
    "freight by state",
    "average order value",
    "cancelled orders"
]

difficulties = ["easy", "medium", "hard"]

os.makedirs("training", exist_ok=True)

with open("training/train.jsonl", "a") as file:
    for topic in topics:
        for difficulty in difficulties:
            kept = 0

            try:
                pairs = ask_for_pairs(topic, difficulty)
            except Exception as e:
                print(f"{topic} ({difficulty}): skipped ({e})")
                continue

            for pair in pairs:
                result = run_sql(pair["sql"])

                if result is not None and len(result) > 0:
                    file.write(json.dumps(pair) + "\n")
                    kept += 1

            print(f"{topic} ({difficulty}): kept {kept} pairs")