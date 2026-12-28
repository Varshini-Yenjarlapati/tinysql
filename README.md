# TinySQL

TinySQL turns plain English questions into SQL and runs them on a database. I fine-tuned a small open model, Qwen2.5-Coder-1.5B, on 1,351 question and SQL pairs about a Brazilian online store. On a 60-question test set, correct answers went from 33% to 55%, or 72% when rounding differences are ignored.

![TinySQL demo](assets/demo.gif)

[Model on Hugging Face](https://huggingface.co/Reddy9/tinysql-qwen-lora)

## Results

Each model got the same 60 questions, the same prompt and the same database schema. A query counts as correct only if running it returns the expected answer.

| Model | Strict | Ignoring rounding |
|---|---|---|
| Qwen2.5-Coder-1.5B (before training) | 20/60 (33%) | 20/60 (33%) |
| **TinySQL (after training)** | **33/60 (55%)** | **43/60 (72%)** |
| Claude Haiku (for comparison) | 46/60 (77%) | 48/60 (80%) |

I added the second column after seeing that 10 of TinySQL's misses were correct except for rounding. The strict score is the original measure.

Strict score by difficulty:

| Difficulty | Before training | After training |
|---|---|---|
| Easy | 12/20 | 17/20 |
| Medium | 5/25 | 12/25 |
| Hard | 3/15 | 4/15 |

Queries that failed to run dropped from 16 to 4.

### Example

Question: *How many orders were delivered?*

- **Before training:** the model counted orders that had a delivery date. That is wrong here, because missing dates are stored as empty text, not as `NULL`.
- **After training:** it uses the order status, which gives the correct answer of 96,478.

```sql
SELECT COUNT(*) AS delivered_order_count FROM orders WHERE order_status = 'delivered';
```

## How it works

1. **Test set:** 60 questions with expected answers: 20 easy, 25 medium and 15 hard.
2. **Training data:** Claude Haiku generated 1,476 question and SQL pairs. I removed 63 duplicates and 62 pairs that were too similar to test questions, which left 1,351.
3. **Training:** LoRA fine-tuning with Unsloth on a free Kaggle T4 GPU. It ran for 2 epochs in about 12 minutes and trained 1.18% of the model's parameters.
4. **Grading:** a script runs each predicted query and compares its result with the expected one.
5. **Demo:** a Gradio app writes the SQL, runs it on a read-only database and shows the result.

## Run the demo

You need Python and the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle. The database is not included in this repo.

1. Load the Olist CSV files into a SQLite database called `olist.db`, using the table names in `app/schema.txt`. Save it in the `app` folder.
2. Install the packages and start the app:

```bash
pip install -r app/requirements.txt gradio spaces
python app/app.py
```

3. Open http://127.0.0.1:7860. The first run downloads about 3 GB.

## Project structure

| Folder | What it holds |
|---|---|
| `app/` | Gradio demo |
| `eval/` | Test set, grading scripts and each model's predictions |
| `training/` | Data generation, data cleaning and training pairs |

## Limitations

- It only knows this one database. I have not tested it on others.
- Sixty questions is a small test, so the scores are approximate.
- Hard questions are still weak, at 4 out of 15.
- Common mistakes are missing joins, extra rounding, using English names for product categories stored in Portuguese, and counting `customer_id` instead of `customer_unique_id`.
- I removed training questions that closely matched the test set, but some reworded ones could remain.
- Claude Haiku wrote the training data and is also the comparison model.

## Next steps

- Publish the live demo on Hugging Face Spaces.
- Improve the training data for joins, rounding and category names, then test on new questions.

## Credits

- Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0
- Base model: [Qwen2.5-Coder-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct)
