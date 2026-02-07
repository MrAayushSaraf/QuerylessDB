import streamlit as st
from pymongo import MongoClient
import litellm
import json

# -----------------------------
# CONFIG
# -----------------------------
MODEL_NAME = "ollama/minimax-m2:cloud"

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "companyDB"
COLLECTION_NAME = "employees"

# -----------------------------
# MongoDB Connection
# -----------------------------
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="NL → NoSQL Query App", layout="wide")

st.title("🧠 Natural Language to NoSQL (MongoDB)")
st.write("Ask questions in plain English. Runs fully offline using Ollama.")

user_query = st.text_area(
    "Enter your question:",
    placeholder="Example: Show all employees in IT department with salary greater than 60000"
)

# -----------------------------
# Prompt for LLM
# -----------------------------
def generate_mongo_query(nl_query):
    prompt = f"""
You are an expert MongoDB assistant.

Convert the following natural language request into a valid MongoDB find query.
Return ONLY valid JSON.

Collection schema:
- name (string)
- age (number)
- department (string)
- salary (number)
- location (string)

Natural language query:
"{nl_query}"

Output format:
{{
  "filter": {{}},
  "projection": {{}}
}}
"""

    response = litellm.completion(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
    )

    return response["choices"][0]["message"]["content"]

# -----------------------------
# Button Action
# -----------------------------
if st.button("Generate & Execute Query"):
    if not user_query.strip():
        st.warning("Please enter a query.")
    else:
        with st.spinner("Generating MongoDB query..."):
            llm_output = generate_mongo_query(user_query)

        st.subheader("🧾 Generated MongoDB Query")
        st.code(llm_output, language="json")

        try:
            query_json = json.loads(llm_output)
            filter_query = query_json.get("filter", {})
            projection = query_json.get("projection", {})

            results = list(collection.find(filter_query, projection))

            st.subheader("📊 Query Results")

            if results:
                for r in results:
                    r["_id"] = str(r["_id"])
                st.json(results)
            else:
                st.info("No records found.")

        except Exception as e:
            st.error("Failed to execute query")
            st.exception(e)
