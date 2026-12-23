
from openai import OpenAI
import json
import os

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"

MEMORY_FILE = "FitnessAgent-content.txt"


SYSTEM_PROMPT = """
You are a Personal Fitness Coach.

You help users:
- Create workout plans.
- Understand fitness and exercises.
- Calculate BMI.
- Calculate protein requirements.
- Track completed workouts.

Explain everything in simple language.
Use Python tools for calculations and workout records.
"""


# =================================
# 1. BMI CALCULATOR
# =================================

def calculate_bmi(weight, height):

    height = height / 100

    bmi = weight / (height ** 2)

    return {
        "BMI": round(bmi, 2)
    }


# =================================
# 2. PROTEIN CALCULATOR
# =================================

def calculate_protein(weight):

    protein = weight * 1.6

    return {
        "daily_protein_grams": round(protein)
    }


# =================================
# 3. SAVE WORKOUT
# =================================

def save_workout(exercise, duration):

    workouts = []

    if os.path.exists("workouts.json"):
        with open("workouts.json", "r") as file:
            workouts = json.load(file)

    workout = {
        "exercise": exercise,
        "duration_minutes": duration
    }

    workouts.append(workout)

    with open("workouts.json", "w") as file:
        json.dump(workouts, file, indent=4)

    return {
        "message": "Workout saved successfully!",
        "workout": workout
    }


# =================================
# 4. TOOL DEFINITIONS
# =================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_bmi",
            "description": "Calculate BMI using weight in kg and height in cm.",
            "parameters": {
                "type": "object",
                "properties": {
                    "weight": {"type": "number"},
                    "height": {"type": "number"}
                },
                "required": ["weight", "height"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_protein",
            "description": "Calculate daily protein using body weight in kg.",
            "parameters": {
                "type": "object",
                "properties": {
                    "weight": {"type": "number"}
                },
                "required": ["weight"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_workout",
            "description": "Save a completed workout.",
            "parameters": {
                "type": "object",
                "properties": {
                    "exercise": {"type": "string"},
                    "duration": {"type": "integer"}
                },
                "required": ["exercise", "duration"]
            }
        }
    }
]


# =================================
# 5. EXECUTE TOOLS
# =================================

FUNCTIONS = {
    "calculate_bmi": calculate_bmi,
    "calculate_protein": calculate_protein,
    "save_workout": save_workout
}


def execute_tool(tool_call):

    name = tool_call.function.name

    arguments = json.loads(
        tool_call.function.arguments
    )

    return FUNCTIONS[name](**arguments)


# =================================
# 6. LOAD MEMORY
# =================================

def load_memory():

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    if os.path.exists(MEMORY_FILE):

        with open(MEMORY_FILE, "r") as file:

            for line in file:
                if line.strip():
                    messages.append(json.loads(line))

    return messages


def save_memory(message):

    with open(MEMORY_FILE, "a") as file:
        file.write(json.dumps(message) + "\n")


# =================================
# 7. FITNESS AGENT
# =================================

def fitness_agent():

    messages = load_memory()

    print("Fitness Coach Started!")
    print("Type exit to stop.\n")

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

        while True:

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:

                answer = assistant_message.content

                final_message = {
                    "role": "assistant",
                    "content": answer
                }

                messages.append(final_message)
                save_memory(final_message)

                print("\nFitness Coach:", answer, "\n")
                break

            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            for tool_call in assistant_message.tool_calls:

                result = execute_tool(tool_call)

                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                }

                messages.append(tool_message)


fitness_agent()



# Calculate my BMI. Weight is 75 kg and height is 175 cm.

# I weigh 75 kg. Calculate my daily protein requirement.

# I completed chest workout for 45 minutes. Save it.

# Create a beginner-friendly 3-day gym workout plan.

# Calculate my BMI. Weight is 75 kg and height is 175 cm.

# I weigh 75 kg. Calculate my daily protein requirement.

# I completed chest workout for 45 minutes. Save it.

# Create a beginner-friendly 3-day gym workout plan.

# What is the difference between strength training and cardio?

# How can I build muscle as a beginner?

# How many days per week should I go to the gym?

# What are the benefits of walking daily?

# Create a beginner-friendly 3-day workout plan.

# Calculate my BMI. My weight is 75 kg and height is 175 cm.

# My weight is 85 kg and height is 180 cm. Calculate my BMI.

# What does a BMI of 24.5 mean?

# I weigh 70 kg. Calculate my daily protein requirement.

# My weight is 80 kg. How much protein should I consume for muscle gain?

# Calculate protein requirements for someone weighing 65 kg.

# I completed chest workout for 45 minutes. Save it.

# I did running for 30 minutes. Record my workout.

# I completed leg day for 60 minutes. Save this session.

# My weight is 75 kg.

# Calculate my protein requirement.

# What weight did I tell you earlier?

# I completed chest workout for 45 minutes. Save it.

# What workout did I complete?