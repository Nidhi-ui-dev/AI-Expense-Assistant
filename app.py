
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import sqlite3

conn=sqlite3.connect("expense.db")
cursor=conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL,
    category TEXT
)
""")

conn.commit()


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

st.title("AI Expense Assistant")
st.write("Your personal AI-powered expense tracker")

# # Store expenses
# if "expenses" not in st.session_state:
#     st.session_state.expenses = []

#Create chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Expense tool
#Save expenses in SQLite.
def add_expense(amount: float, category: str):
    cursor.execute(
        "INSERT INTO expenses (amount, category) VALUES (?, ?)",
        (amount, category)
    )
    conn.commit()

    return f"₹{amount} added for {category}"
#Calculate total expenses
#Calculate total from SQLite
def get_total():
    cursor.execute("SELECT SUM(amount) FROM expenses")
    return cursor.fetchone()[0] or 0


#View expenses from SQLite
def view_expenses():
    cursor.execute("SELECT * FROM expenses")
    return cursor.fetchall()

#: Display previous message 
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
# User input
user_input = st.chat_input("Enter your expense...")


if user_input:

    st.session_state.messages.append({
    "role": "user",
    "content": user_input
})
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=user_input,
            config=types.GenerateContentConfig(
                tools=[add_expense, get_total,view_expenses ]
            )
        )

        st.write(response.text)

        st.session_state.messages.append({
    "role": "assistant",
    "content": response.text
})

        # if st.session_state.expenses:
        #     st.subheader("Your Expenses")
        #     st.table(st.session_state.expenses)

        expenses = view_expenses()

        if expenses:
          st.subheader("Your Expenses")
          st.table(expenses)

    except Exception as e:
        st.error(f"Something went wrong: {e}")

