
from grader import get_schema

schema = get_schema()

with open("eval/schema.txt", "w") as file:
    file.write(schema)

print(schema)
