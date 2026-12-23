
from openai import OpenAI
import json, re, os, time

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

MEMORY_FILE = "5.CFOAgent-content.txt"

SYSTEM_PROMPT = """
You are a Personal CFO (Chief Financial Officer) Assistant.

Your responsibilities:
1. Help users manage their personal finances.
2. Analyze income and expenses.
3. Create monthly and yearly budgets.
4. Calculate savings and remaining balances.
5. Identify unnecessary spending.
6. Suggest ways to improve financial management.
7. Remember financial information from previous conversations.

Always:
- Use PKR as the default currency.
- Present calculations clearly.
- Explain financial concepts in simple language.
- Never invent financial figures.
- Ask questions when required information is missing.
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


def cfo_agent():

    messages = load_memory()

    print("Personal CFO Agent Started!")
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
            temperature=0.3
        )

        answer = response.choices[0].message.content

        assistant_message = {
            "role": "assistant",
            "content": answer
        }

        messages.append(assistant_message)
        save_memory(assistant_message)

        print("\nCFO Agent:", answer, "\n")


cfo_agent()

## 3. Sample questions

### A. Goal-based questions

# These require the CFO agent to achieve a specific financial objective.

# | # | Question | Expected goal |
# |---|---|---|
# | 1 | Create a monthly budget for me with a salary of 200,000 PKR. | Budget creation |
# | 2 | Help me save 500,000 PKR in 12 months. | Savings planning |
# | 3 | Reduce my monthly expenses by 20%. | Cost optimization |
# | 4 | Calculate how much I can save every month. | Savings calculation |
# | 5 | Create a financial plan for buying a car worth 3 million PKR. | Purchase planning |
# | 6 | Divide my salary into savings, expenses and investments. | Income allocation |
# | 7 | Help me clear my 200,000 PKR debt in 6 months. | Debt repayment planning |
# | 8 | Prepare a yearly financial plan. | Financial planning |

# ### B. Non-goal-based questions

# These are informational or conversational questions.

# | # | Question | Expected response |
# |---|---|---|
# | 1 | What is a CFO? | Definition |
# | 2 | What is cash flow? | Explanation |
# | 3 | What is the difference between revenue and profit? | Comparison |
# | 4 | Why is budgeting important? | Explanation |
# | 5 | What is compound interest? | Financial education |
# | 6 | What is an emergency fund? | Definition |
# | 7 | What is the 50/30/20 budgeting rule? | Explanation |
# | 8 | Why should businesses monitor their expenses? | Business knowledge |

# ## 4. Example conversation

# <box border radius="lg" padding={3} gap={3}>
#   <box gap={1}>
#     <text color="secondary" size="xs" weight="medium">USER</text>
#     I earn 200,000 PKR per month. My expenses are 80,000 for rent, 30,000 for food, 15,000 for transport and 10,000 for utilities.
#   </box>
#   <divider color="subtle"/>
#   <box gap={1}>
#     <text color="secondary" size="xs" weight="medium">CFO AGENT</text>
#     Based on your provided figures:
#     <table>
#       <table-row><table-cell>Monthly income</table-cell><table-cell align="end">200,000</table-cell></table-row>
#       <table-row><table-cell>Total expenses</table-cell><table-cell align="end">135,000</table-cell></table-row>
#       <table-row><table-cell>Remaining balance</table-cell><table-cell align="end">65,000</table-cell></table-row>
#     </table>
#     You have 65,000 PKR remaining after these expenses.
#   </box>
#   <divider color="subtle"/>
#   <box gap={1}>
#     <text color="secondary" size="xs" weight="medium">USER</text>
#     How much can I save in one year if I save all my remaining balance?
#   </box>
#   <divider color="subtle"/>
#   <box gap={1}>
#     <text color="secondary" size="xs" weight="medium">CFO AGENT</text>
#     Your potential annual savings would be:

#     65,000 × 12 = **780,000 PKR**

#     This assumes your income and expenses remain unchanged.
#   </box>
# </box>

# ## 5. Test the agent's memory

# Try these questions sequentially:

# 1. I earn 200,000 PKR per month.
# 2. My rent is 80,000 PKR.
# 3. My food expenses are 30,000 PKR.
# 4. My transport expenses are 15,000 PKR.
# 5. What is my monthly income?
# 6. How much do I spend on rent?
# 7. What is my total monthly expenditure?
# 8. How much money do I have remaining?
# 9. How much can I save in a year?

# ## 6. What concepts are you learning?

# | Concept | Implementation |
# |---|---|
# | Agent Role | Personal CFO |
# | System Prompt | Financial instructions |
# | Context | Financial conversation |
# | Persistent Memory | `5.CFOAgent-content.txt` |
# | LLM | Ollama Llama 3.2 |
# | Reasoning | Budget and savings analysis |

# **Important distinction:** This is currently a conversational CFO assistant, not an autonomous financial agent. It does not connect to bank accounts, verify transactions, or execute financial operations. Its calculations should be independently verified before making financial decisions.

# **Next progression:** Upgrade this CFO into a tool-calling agent with Python functions such as `calculate_monthly_savings()`, `calculate_expenses()` and `generate_budget()`. This will demonstrate how an LLM can decide when to use external tools instead of doing everything through conversation.






# Your Personal CFO Agent can cover a wide range of personal finance and business finance use cases. Think of it as a virtual Chief Financial Officer that helps users understand, organize, analyze, and plan their finances.

# Here are practical use cases you can use to teach and demonstrate your agent.
# 1. Personal Finance Management
# Use case	Example user question
# Income tracking	How much do I earn monthly?
# Expense analysis	Where am I spending most of my money?
# Monthly budgeting	Create a monthly budget for me.
# Savings tracking	How much money can I save every month?
# Cash flow management	Calculate my monthly cash flow.
# Spending analysis	Compare my expenses across categories.
# Emergency fund	How much should I keep for emergencies?
# Financial goals	Help me save 500,000 PKR in one year.
# 2. Business Financial Management
# Use case	Example user question
# Revenue analysis	What was my total revenue this month?
# Profit calculation	Calculate my monthly net profit.
# Expense management	Which business expenses can I reduce?
# Cash flow forecasting	Will I have enough cash next month?
# Budget planning	Prepare an annual business budget.
# Financial reporting	Generate a monthly financial summary.
# Break-even analysis	How many products must I sell to break even?
# Profit margin	Calculate my gross and net profit margins.
# 3. Investment & Wealth Planning
# Use case	Example user question
# Investment education	Explain mutual funds.
# Portfolio analysis	Analyze my investment allocation.
# Return calculation	Calculate my annual investment return.
# Risk understanding	Explain the risks of investing in stocks.
# Retirement planning	How much should I save for retirement?
# Wealth planning	Help me create a long-term savings plan.
# 4. Debt & Loan Management
# Use case	Example user question
# Loan calculation	Calculate my monthly loan installment.
# Debt repayment	Create a 12-month debt repayment plan.
# Interest calculation	How much interest will I pay?
# Debt prioritization	Which loan should I pay off first?
# Credit management	How can I manage multiple loans?
# 5. Financial Decision Support
# This is where your CFO becomes particularly interesting.
# Use case	Example user question
# Purchase decisions	Can I afford a car worth 3 million PKR?
# Hiring decisions	Can my company afford two new employees?
# Business expansion	Can I afford to open another branch?
# Cost optimization	What happens if I reduce expenses by 15%?
# Scenario analysis	What happens if my revenue drops by 20%?
# Salary planning	Can I increase employee salaries by 10%?