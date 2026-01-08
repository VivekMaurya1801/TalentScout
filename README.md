TalentScout – AI Hiring Assistant Chatbot


Project Overview
----------------
This project is an AI-powered Hiring Assistant chatbot built for TalentScout, a fictional
technology recruitment agency. The chatbot automates the initial screening of candidates
by collecting basic information and conducting a technical interview based on the
candidate’s declared tech stack.

The chatbot interacts in a conversational manner, maintains interview context, and
asks relevant technical questions to assess the candidate’s proficiency.


Installation Instructions
-------------------------
1. Clone the GitHub repository
   git clone <repository-url>
   cd talentscout-hiring-assistant

2. Install required dependencies
   pip install -r requirements.txt

3. Set the Groq API key as an environment variable
   Windows (PowerShell):
   setx GROQ_API_KEY "your_api_key_here"

4. Run the Streamlit application
   streamlit run app.py


Usage Guide
-----------
1. Launch the application using Streamlit.
2. The chatbot greets the user and starts collecting candidate details step-by-step.
3. The user provides information such as name, email, phone number, experience,
   desired position, location, and tech stack.
4. After the tech stack is provided, the chatbot generates technical questions for
   each technology.
5. The candidate answers the questions one by one.
6. After all questions are completed, the chatbot ends the interview politely.


Technical Details
-----------------
Programming Language:
- Python

Libraries and Tools Used:
- Streamlit: for building the chat-based user interface
- Groq SDK: for calling the LLaMA language model
- Regular Expressions (re): for input validation
- Streamlit Session State: for managing conversation flow and context

Model Details:
- LLaMA 3.1 – 8B Instant (via Groq API)

Architectural Decisions:
- A state-driven approach is used to control the interview flow
  (information collection → technical interview → end).
- Session state is used to store candidate data, tech stack, questions, and answers.
- The application runs locally without persistent data storage.


Prompt Design
-------------
A system prompt is used to define the chatbot’s role as a professional hiring assistant.
It enforces rules such as asking one question at a time, maintaining a professional
interview tone, and not deviating from the hiring context.

For technical question generation, dynamic user prompts are created for each technology
in the candidate’s tech stack. These prompts instruct the model to generate exactly five
relevant technical interview questions in a structured format. This ensures consistent,
focused, and interview-appropriate responses from the language model.


Challenges & Solutions
----------------------
Challenge:
Managing a multi-step interview flow while keeping the conversation context intact.

Solution:
Streamlit session state was used to track the interview stage, candidate details,
current technology, and question index.

Challenge:
Ensuring the language model generates relevant and well-structured technical questions.

Solution:
Clear and constrained prompts were designed to control output format and maintain
technical relevance.
