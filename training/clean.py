
import json
import csv
from difflib import SequenceMatcher

seen = set()
keep = []
count = 0

# Step 1: Remove exact duplicate questions
with open('training/train.jsonl', 'r') as file:
    for line in file:
        count += 1
        pair = json.loads(line)

        question = pair["question"].lower().strip(" ?. ")

        if question not in seen:
            seen.add(question)
            keep.append(pair)

# Step 2: Load test questions
test_questions = []

with open('eval/test_set.csv', 'r') as file:
    reader = csv.DictReader(file)

    for row in reader:
        question = row["question"].lower().strip(" ?. ")
        test_questions.append(question)

# Step 3: Compare training questions against test questions
final = []

for pair in keep:
    train_question = pair["question"].lower().strip(" ?. ")

    highest_score = 0
    matched_question = ""

    for test_question in test_questions:
        score = SequenceMatcher(
            None, train_question, test_question
        ).ratio()

        if score > highest_score:
            highest_score = score
            matched_question = test_question

    # Step 4: Remove questions with high similarity
    if highest_score >= 0.8:
        print("Overlap score:", round(highest_score, 3))
        print("Training question:", train_question)
        print("Matching test question:", matched_question)
        print("-----------------------------")
    else:
        final.append(pair)

# Step 5: Write cleaned dataset
with open('training/train_clean.jsonl', 'w') as newfile:
    for pair in final:
        newfile.write(json.dumps(pair) + "\n")

# Step 6: Print summary
overlap_removed = len(keep) - len(final)

print("Original pairs:", count)
print("Exact duplicates removed:", count - len(keep))
print("Train-test overlaps removed:", overlap_removed)
print("Final training pairs:", len(final))
