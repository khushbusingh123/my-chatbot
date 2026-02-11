import time
from google import genai

# 1. SETUP: Replace with your actual key (AIza...)
MY_KEY = "AIzaSyBnWeD-WTu66sr9xXYNPWinXgDlDs-kOds"
client = genai.Client(api_key=MY_KEY)

# 2. MODEL SELECTION: 2.5-flash-lite has the best free quota in 2026
MODEL_NAME = 'gemini-2.5-flash-lite'

print(f"🤖 Bot Online (Model: {MODEL_NAME})")
print("Type 'bye' to exit.")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ["bye", "exit", "quit"]:
        print("🤖 AI: Goodbye!")
        break

    # 3. THE CHAT LOOP (with safety retry)
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=user_input
        )
        print(f"🤖 AI: {response.text}")

    except Exception as e:
        error_msg = str(e)

        # If the server says "Wait 60 seconds", we help you out:
        if "429" in error_msg:
            print("❌ System Busy: Google is rate-limiting the free tier.")
            print("Action: Please wait 60 seconds before typing again.")
        elif "404" in error_msg:
            print("❌ Model Error: This model name might be retired.")
            print("Action: Try changing MODEL_NAME to 'gemini-1.5-flash'")
        else:
            print(f"❌ Error: {e}")