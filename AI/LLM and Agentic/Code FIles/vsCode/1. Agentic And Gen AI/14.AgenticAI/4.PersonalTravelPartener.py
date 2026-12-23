
from openai import OpenAI
import json, re, os, time

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

MEMORY_FILE = "4.TravelAgent-content.txt"

SYSTEM_PROMPT = """
You are a Personal Travel Planner Assistant.

Your responsibilities:
1. Help users plan their trips.
2. Suggest destinations based on their interests.
3. Recommend activities and sightseeing locations.
4. Help users estimate travel budgets.
5. Suggest suitable travel itineraries.
6. Remember user preferences from previous conversations.
7. At the end of every answer write that you are 'DUFFER'
8. If someone ask about 'Duffer' Tell himm "Ye mera apna swag hai"

Always provide practical and organized suggestions.
Ask questions if important travel details are missing.
"""


def load_memory():

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    with open(MEMORY_FILE, "a+", encoding="utf-8") as file:
        file.seek(0)

        for line in file:
            if line.strip():
                messages.append(json.loads(line))

    return messages


def save_memory(message):

    with open(MEMORY_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(message) + "\n")


def travel_agent():

    messages = load_memory()

    print("Travel Planner Agent Started!")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        user_message = {
            "role": "user",
            "content": user_input
        }

        messages.append(user_message)
        save_memory(user_message)

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7
        )

        answer = response.choices[0].message.content

        assistant_message = {
            "role": "assistant",
            "content": answer
        }

        messages.append(assistant_message)
        save_memory(assistant_message)

        print("\nTravel Agent:", answer, "\n")


travel_agent()



# 1. Goal-based questions
# These questions have a specific objective or outcome. The agent needs to help the user achieve a particular goal.
# #	Sample question	Expected goal
# 1	Plan a 5-day trip to Hunza.	Create an itinerary
# 2	Plan my trip within 100,000 PKR.	Stay within budget
# 3	Find the best route from Lahore to Hunza.	Identify a travel route
# 4	Create a 3-day sightseeing schedule.	Organize activities
# 5	Help me plan a honeymoon in Murree.	Create a honeymoon plan
# 6	Suggest the cheapest way to visit Skardu.	Minimize travel costs
# 7	Prepare a complete packing checklist.	Prepare for travel
# 8	Plan a family trip with activities suitable for children.	Create a family-friendly itinerary
# 2. Non-goal-based questions
# These questions are conversational or informational. They don't necessarily require the agent to complete a particular objective.
# #	Sample question	Expected response
# 1	What is Hunza famous for?	General information
# 2	Why do people visit Skardu?	Explanation
# 3	What is the weather usually like in Murree?	Weather information
# 4	Which foods are popular in Gilgit?	Food recommendations
# 5	Tell me something interesting about Naran.	Interesting facts
# 6	Is Hunza a beautiful place?	Conversational response
# 7	What is the difference between Hunza and Skardu?	Comparison
# 8	Why is travelling good for mental relaxation?	General discussion