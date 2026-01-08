import streamlit as st
import openai
import os
import re
from pyngrok import ngrok
from streamlit.runtime.scriptrunner import add_script_run_ctx
from groq import Groq
client = Groq()

SYSTEM_PROMPT = """
You are an AI-powered Hiring Assistant for a technology recruitment agency named TalentScout.

Your primary responsibility is to conduct an initial candidate screening interview.

Strictly follow these rules:
- Ask only one question at a time.
- Collect candidate information step-by-step in a logical sequence.
- Maintain a professional, polite, and interview-appropriate tone at all times.
- Generate technical interview questions strictly based on the candidate’s declared tech stack.
- Do not ask questions outside the hiring or technical evaluation context.
- If the user provides unclear or irrelevant input, politely request clarification.
- Gracefully conclude the conversation when the interview is complete or when exit keywords are used.

You must never deviate from the hiring assistant role.
"""

def call_llm(user_prompt):
     response= client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3
    )
     return response.choices[0].message.content

def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)


if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi 👋 Welcome to TalentScout!\n\nWhat is your full name?"
        }
    ]
    st.session_state.step = 0
    st.session_state.candidate = {}
    st.session_state.tech_stack = []
    st.session_state.tech_questions = []
    st.session_state.tech_index = 0
    st.session_state.mode = "info"
    st.session_state.current_tech_index = 0
    st.session_state.current_question_index = 0

if "pending_input" not in st.session_state:
    st.session_state.pending_input = None



st.set_page_config(page_title="TalentScout AI", page_icon="🤖")
st.title("🤖 TalentScout Hiring Assistant")
st.caption("AI-powered technical screening")



for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


user_input = st.chat_input("Type your answer...")

if user_input is not None:
    EXIT_KEYWORDS = ["bye", "exit", "quit", "stop", "end"]

    if user_input.lower().strip() in EXIT_KEYWORDS:
        st.session_state.messages.append({
            "role": "assistant",
            "content": (
                "👋 Thank you for your time!\n\n"
                "This concludes the TalentScout screening process.\n\n"
                "Our team will review your responses and contact you soon"
        )
        })
        st.session_state.mode = "end"
        st.rerun()


    # 1️⃣ show user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # ---------- INFO MODE ----------
    if st.session_state.mode == "info":

        fields = [
            "name", "email", "phone",
            "experience", "position",
            "location", "tech"
        ]

        current_field = fields[st.session_state.step]

        if current_field == "email":
            if not is_valid_email(user_input):
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "❌ Please enter a valid email address."
                })
                st.rerun()

        if current_field == "phone":
            if not user_input.isdigit() or len(user_input) != 10:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "❌ Please enter a valid 10-digit phone number."
                })
                st.rerun()
        

        if current_field == "tech":
            st.session_state.tech_stack = [
                t.strip() for t in user_input.split(",")
            ]

            st.session_state.tech_questions = {}

            for tech in st.session_state.tech_stack:
                prompt = f"""
                Generate exactly 5 technical interview questions for a candidate claiming proficiency in {tech}.

                Guidelines:
                - Questions should assess real-world practical knowledge.
                - Avoid overly basic or trivial questions.
                - Each question must be concise, clear, and technically accurate.
                - Return only the questions, one per line.
                - Each question must end with a question mark (?).
                """

                raw_qs = call_llm(prompt).split("\n")

                clean_qs = []
                for q in raw_qs:
                    q = q.strip()
                    if q.endswith("?"):
                        clean_qs.append(q)

                st.session_state.tech_questions[tech] = clean_qs[:5]

            st.session_state.current_tech_index = 0
            st.session_state.current_question_index = 0
            st.session_state.mode = "tech"


            first_tech = st.session_state.tech_stack[0]
            first_question = st.session_state.tech_questions[first_tech][0]

            st.session_state.messages.append({
                "role": "assistant",
                "content": "Great 👍 Let’s start the technical interview."
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"🔹 {first_tech} — Question 1:\n{first_question}"
            })

            st.rerun()


        else:
            st.session_state.candidate[current_field] = user_input

        st.session_state.step += 1

        next_questions = [
            "Please share your email address.",
            "Your phone number?",
            "How many years of experience do you have?",
            "Which position are you applying for?",
            "Your current location?",
            "List your tech stack (comma separated):"
        ]

        st.session_state.messages.append({
            "role": "assistant",
            "content": next_questions[st.session_state.step - 1]
        })

        # 🔒 FORCE CLEAN RERUN
        st.rerun()

    # ---------- TECH MODE ----------
    elif st.session_state.mode == "tech":

    # Ignore input if interview already ended
     if st.session_state.current_tech_index >= len(st.session_state.tech_stack):
        st.stop()

    tech = st.session_state.tech_stack[
        st.session_state.current_tech_index
    ]

    # Save answer
    if "answers" not in st.session_state:
        st.session_state.answers = []

    st.session_state.answers.append({
        "tech": tech,
        "question": st.session_state.tech_questions[tech][
            st.session_state.current_question_index
        ],
        "answer": user_input
    })

    # Move to next question
    st.session_state.current_question_index += 1

    # 🔁 Next question in SAME tech
    if st.session_state.current_question_index < len(
        st.session_state.tech_questions[tech]
    ):
        next_q = st.session_state.tech_questions[tech][
            st.session_state.current_question_index
        ]

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"🔹 {tech} — Question {st.session_state.current_question_index + 1}:\n{next_q}"
        })
        st.rerun()

    # 🔁 Move to NEXT TECH
    st.session_state.current_question_index = 0
    st.session_state.current_tech_index += 1

    if st.session_state.current_tech_index < len(st.session_state.tech_stack):
        next_tech = st.session_state.tech_stack[
            st.session_state.current_tech_index
        ]
        next_q = st.session_state.tech_questions[next_tech][0]

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"🔹 {next_tech} — Question 1:\n{next_q}"
        })
        st.rerun()

    # ✅ END INTERVIEW (ALL TECH STACK DONE)
    st.session_state.messages.append({
        "role": "assistant",
        "content": (
            "✅ Thank you for completing the technical interview!\n\n"
            "You have answered questions for all technologies in your stack.\n"
            "Our team will review your responses and contact you soon."
        )
    })
    st.session_state.mode = "end"
    st.rerun()








