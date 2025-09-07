
import json
import requests
import streamlit as st

# ----------------------------
# 1️⃣ Grok API config
# ----------------------------
GROK_API_KEY = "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"
GROK_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# ----------------------------
# 2️⃣ Load JSON dataset
# ----------------------------
@st.cache_data
def load_json(path="universities.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

data = load_json()

# ----------------------------
# 3️⃣ Flatten JSON into text context
# ----------------------------
@st.cache_data
def build_context(json_data):
    context_text = ""
    for uni_name, uni_info in json_data.items():
        programs = uni_info.get("programs", {})
        for program_name, info in programs.items():
            context_text += f"""
University: {uni_name}
Program: {program_name}
Fee per semester: {info.get('fee_per_semester', 'N/A')}
Deadline: {info.get('deadline', 'N/A')}
Eligibility: {info.get('eligibility', 'N/A')}
Admission process: {info.get('admission_process', 'N/A')}
"""
    return context_text

context_text = build_context(data)

# ----------------------------
# 4️⃣ Query Grok API concisely
# ----------------------------
def query_grok_api(context_text, user_question):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful university admission assistant. "
                "Answer the user's question concisely and only provide the specific information asked. "
                "Do not include unnecessary details."
            )
        },
        {
            "role": "user",
            "content": f"{context_text}\n\nQuestion: {user_question}"
        }
    ]
    payload = {
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "messages": messages
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROK_API_KEY}"
    }
    response = requests.post(GROK_API_URL, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"Error: {response.status_code} {response.text}"

# ----------------------------
# 5️⃣ Streamlit Interface
# ----------------------------
st.set_page_config(page_title="Admission Chatbot", page_icon="🎓")
st.title("🎓 University Admission Chatbot")
st.write("Ask any question about university admissions! e.g., fees, deadlines, eligibility, or admission process.")

user_query = st.text_input("Type your question here:")

if user_query:
    answer = query_grok_api(context_text, user_query)
    st.subheader("Answer:")
    st.write(answer)
