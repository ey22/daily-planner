import streamlit as st  # For creating the web UI
import requests  # For sending API requests to Hugging Face
import os

# Defines page style with HTML and CSS
st.markdown(
    """
    <style>
        .big-font {
          font-size: 20px !important;
          font-weight: bold;
          margin-bottom: 0px;
      }
        .stApp {
            background-color: #35495e;
        }
    </style>
    """,
    # Allows HTML and CSS code to run (unsafe content).
    unsafe_allow_html=True
)

# Set the page title
st.title("🧠 Daily Planner")

# Create a text area for the user to enter what they want to do today
st.markdown('<p class="big-font">📝 What do you want to do today?</p>', unsafe_allow_html=True)
user_input = st.text_area("", "")

# Multiple selection box for the user to select their mood
st.markdown('<p class="big-font">🎭 Choose your mood</p>', unsafe_allow_html=True)
mood = st.multiselect("", ["⚡ Energetic", "😴 Tired", "😐 Neutral", "😰 Anxious", "🚀 Motivated"])

# Retrieve the Hugging Face API key from the system environment variables for secure access
hf_token = os.environ.get('HUGGING_FACE_API_KEY')
if hf_token == "":
    print("Please give a valid hugging face token")

# If the user clicks the "Generate Plan" button
if st.button("Generate Plan"):

    # Check if both the input and token are provided
    if not user_input or not hf_token:
        st.warning("Please enter your plan and token!")
    else:
      with st.spinner("Generating your plan... Please wait ⏳"):
        # Set up the authorization headers for the API request
        headers = {
            "Authorization": f"Bearer {hf_token}",
            "Content-Type": "application/json"
        }

        # The endpoint for Hugging Face chat completion requests
        API_URL = "https://router.huggingface.co/v1/chat/completions"

        # Define the prompt template with the user's input injected
        prompt = f"""You are a friendly and smart assistant who helps people organize their day efficiently and with empathy. Your task is to create a **personalized, hour-by-hour daily schedule** based on:
        1. The person's **plans and tasks** for the day.
        2. Their **current mood**, which may affect energy levels, focus, and needs for rest or motivation.
        ### Output Requirements:
        - Provide an **hourly plan** starting from the morning (around 08:00) to bedtime (around 23:00).
        - Use friendly, motivating, and natural language.
        - Make the schedule **realistic** and **sensitive to the user's mood** (e.g. a low-energy mood may call for lighter tasks, breaks, or positive reinforcement).
        - Format your output like this:
        '08:00: Wake up and stretch
        08:30: Breakfast
        09:30: Exercise
        ...
        23:00: Bedtime'
        At the end of the schedule, offer **1–5 personalized tips** to make the most of the day.
        ### Here's my plan for today: {user_input}
        ### My mood: {mood}"""

        # Data to be sent to the API
        payload = {
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "model": "mistralai/Mistral-7B-Instruct-v0.2:featherless-ai"
        }

        # API response
        response = requests.post(API_URL, headers=headers, json=payload)
        # If a successful response is received, display the plan
        if response.status_code == 200:

            plan = response.json()["choices"][0]["message"]["content"]
            st.success("Done! 🎉 Here's your personalized plan:")

            st.text(plan)

            # Display table version of the plan
            st.markdown("### 📋 Tabular View of Your Plan")
            st.download_button(
                label="📥 Download Plan as TXT",
                data=plan,
                file_name="daily_plan.txt",
                mime="text/plain"
            )
        # Show error message
        else:
            st.error(f"Failed to get response. Status code: {response.status_code}")
