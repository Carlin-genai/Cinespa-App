import streamlit as st
import requests
import json

BASE_URL = "http://localhost:5000"

st.set_page_config(page_title="AI + Manual Form Builder", layout="wide")

st.title("🧠📄 Smart Form Builder for Business")

tabs = st.tabs(["🛠️ Manual Builder", "🤖 AI Form Generator", "🧪 Submit to Form"])

# ---------- TAB 1: Manual Builder ----------
with tabs[0]:
    st.subheader("🛠️ Create Form Manually")

    form_title = st.text_input("Form Title")
    form_description = st.text_area("Form Description")

    st.markdown("### Add Questions")
    question_blocks = []

    num_questions = st.number_input("How many questions?", min_value=1, max_value=10, value=1)

    for i in range(num_questions):
        st.markdown(f"#### Question {i+1}")
        q_type = st.selectbox(f"Type of Q{i+1}", ["text", "textarea", "multiple_choice", "checkbox", "dropdown", "rating"], key=f"type_{i}")
        q_label = st.text_input(f"Label for Q{i+1}", key=f"label_{i}")
        q_options = []
        if q_type in ["multiple_choice", "checkbox", "dropdown"]:
            raw = st.text_input(f"Options for Q{i+1} (comma separated)", key=f"options_{i}")
            q_options = [opt.strip() for opt in raw.split(",") if opt.strip()]
        question_blocks.append({
            "type": q_type,
            "label": q_label,
            "options": q_options
        })

    if st.button("🚀 Create Form"):
        payload = {
            "title": form_title,
            "description": form_description,
            "fields": json.dumps(question_blocks)
        }
        res = requests.post(f"{BASE_URL}/create_form", json=payload)
        if res.status_code == 200:
            st.success(f"✅ Form created! Form ID: {res.json()['form_id']}")
        else:
            st.error("❌ Error creating form.")

# ---------- TAB 2: AI Form Generator ----------
with tabs[1]:
    st.subheader("🤖 Generate Form Using AI Prompt")

    ai_prompt = st.text_area("Describe the form you'd like to create")

    if st.button("🧠 Generate with AI"):
        res = requests.post(f"{BASE_URL}/generate_form", json={"prompt": ai_prompt})
        if res.status_code == 200:
            data = res.json()
            st.success("✅ AI Generated Form Preview")
            st.text(f"Title: {data['title']}")
            st.text(f"Description: {data['description']}")
            st.json(data["fields"])
            if st.button("📥 Save This AI Form"):
                payload = {
                    "title": data["title"],
                    "description": data["description"],
                    "fields": json.dumps(data["fields"])
                }
                save_res = requests.post(f"{BASE_URL}/create_form", json=payload)
                if save_res.status_code == 200:
                    st.success(f"✅ AI Form saved! Form ID: {save_res.json()['form_id']}")
        else:
            st.error("❌ Failed to generate form using AI.")

# ---------- TAB 3: Submit to Form ----------
with tabs[2]:
    st.subheader("🧪 Submit a Response")

    form_id = st.number_input("Enter Form ID to Load", min_value=1, step=1)

    if st.button("📥 Load Form"):
        res = requests.get(f"{BASE_URL}/get_form/{form_id}")
        if res.status_code == 200:
            data = res.json()
            st.markdown(f"### {data['title']}")
            st.caption(data["description"])
            fields = json.loads(data["fields"])
            answers = {}

            for field in fields:
                q_type = field.get("type")
                label = field.get("label")
                options = field.get("options", [])

                if q_type == "text":
                    answers[label] = st.text_input(label)
                elif q_type == "textarea":
                    answers[label] = st.text_area(label)
                elif q_type == "multiple_choice":
                    answers[label] = st.radio(label, options)
                elif q_type == "checkbox":
                    answers[label] = st.multiselect(label, options)
                elif q_type == "dropdown":
                    answers[label] = st.selectbox(label, options)
                elif q_type == "rating":
                    answers[label] = st.slider(label, 1, 5)

            if st.button("✅ Submit Response"):
                submit_res = requests.post(f"{BASE_URL}/submit_response/{form_id}", json=answers)
                if submit_res.status_code == 200:
                    st.success("✅ Response submitted successfully!")
                else:
                    st.error("❌ Failed to submit response.")
        else:
            st.error("❌ Form not found.")
