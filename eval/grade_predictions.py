import csv
from grader import is_correct, is_correct_rounded

correct = 0
correct_rounded = 0
total = 0

with open('eval/haiku_predictions.csv', 'r') as file:
    reader = csv.DictReader(file)

    for row in reader:
        total += 1
        predicted_sql = row["predicted_sql"]
        gold_sql = row["sql"]

        predicted_sql = predicted_sql.replace("```sql", "").replace("```", "").strip()

        if is_correct(predicted_sql, gold_sql):
            correct += 1
            print(f"Question {total}: correct")
        else:
            print(f"Question {total}: incorrect")
            print("Predicted:", predicted_sql)
            print("Actual:", gold_sql)

        # Separate rounded check for every question
        if is_correct_rounded(predicted_sql, gold_sql):
            correct_rounded += 1

print(f"\nStrict: {correct} / {total}")
print(f"Ignoring rounding: {correct_rounded} / {total}")

if total > 0:
    print(f"Strict Accuracy: {correct / total * 100:.2f}%")
    print(f"Ignoring Rounding Accuracy: {correct_rounded / total * 100:.2f}%")