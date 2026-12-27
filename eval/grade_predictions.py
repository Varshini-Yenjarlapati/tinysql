
import csv
from grader import is_correct

correct = 0
total = 0

with open('eval/finetuned_predictions.csv', 'r') as file:
    reader = csv.DictReader(file)

    for row in reader:
        total += 1

        predicted_sql = row["predicted_sql"]
        gold_sql = row["sql"]

        # Remove markdown code fences
        predicted_sql = predicted_sql.replace("```sql", "").replace("```", "").strip()

        if is_correct(predicted_sql, gold_sql):
            correct += 1
            print(f"Question {total}: ✅")
        else:
            print(f"Question {total}: ❌")
            print("Predicted:", predicted_sql)
            print("Actual:", gold_sql)

print(f"\nFine-tuned Qwen Score: {correct} / {total}")

if total > 0:
    print(f"Execution Accuracy: {correct / total * 100:.2f}%")
