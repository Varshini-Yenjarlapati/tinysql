from grader import run_sql, is_correct, get_schema 
from dotenv import load_dotenv 
from anthropic import Anthropic
import csv

load_dotenv()
client = Anthropic()

def ask_claude(prompt):
    question = f"{get_schema()}\n\n{prompt}\n\n Reply with only one SQLite query, no explanation"
    response = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": question}]
    )
    for block in response.content:
        if block.type == "text":
            return block.text
    return ""
    
with open('eval/test_set.csv','r')as file:
    reader = csv.DictReader(file)
    correct = 0
    total = 0
    for row in reader:
        total += 1
        predicted_sql = ask_claude(row['question'])
        actual_sql = row['sql']

        predicted_sql = predicted_sql.replace("```sql", "")
        predicted_sql = predicted_sql.replace("```", "")
        predicted_sql = predicted_sql.strip()


        if is_correct(predicted_sql, actual_sql):
            correct += 1
            print(f"question {total}: Correct")
        else:
            print(f"question {total}: Incorrect")
            print(f"Haiku SQL: {predicted_sql}")
            print(f"Actual SQL: {actual_sql}")

print(f"Accuracy: {correct}/{total}")