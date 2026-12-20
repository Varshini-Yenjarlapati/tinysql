import sqlite3

def run_sql(query):
    try:
        conn = sqlite3.connect('data/olist.db')
        cursor = conn.cursor()
        cursor.execute(query)
        result = cursor.fetchall()
        conn.close()
        return result
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        return None


def is_correct(predicted_sql,actual_sql):
    predicted_result = run_sql(predicted_sql)
    actual_result = run_sql(actual_sql)
    
    if predicted_result is None or actual_result is None:
        return False
    
    return sorted(predicted_result,key=str) == sorted(actual_result,key=str)

def get_schema():
   result = run_sql("SELECT sql FROM sqlite_master WHERE type='table';")
   return '\n\n'.join([f"Table: {table[0]}" for table in result])


