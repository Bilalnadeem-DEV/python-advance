
# ## 1. Multi-step workflow patterns

# Most "agent" problems are solved by a small number of **reusable shapes**:

# | Pattern | Shape | Example |
# |---------|-------|---------|
# | **Prompt chaining** | A → B → C, with a *gate* (check) between steps | outline → check → write |
# | **Routing** | classify → one of N branches | ticket router (Module 2) |
# | **Parallelisation (sectioning)** | fan-out to independent steps, fan-in to combine | analyse sentiment + topics at the same time |
# | **Map-reduce (dynamic fan-out)** | one branch **per item**, number unknown in advance | summarise each of N documents |
# | **Evaluator–optimiser loop** | write → review → improve → … | writer/reviewer (Module 2) |
# | **Orchestrator / planner–executor** | plan → execute steps → re-plan | Section 2 |
# | **Autonomous agent** | LLM + tools in a loop | Module 1 agent |

# ```
#  PARALLEL (fan-out / fan-in)            MAP-REDUCE with Send
#           ┌─► sentiment ─┐               ┌─► summarize(doc1) ─┐
#  START ───┼─► topics    ─┼─► combine      ├─► summarize(doc2) ─┼─► combine
#           └─► language  ─┘               └─► summarize(docN) ─┘   (N decided at run time)
# ```

# Think of these six patterns as six different ways of organizing an AI workflow.

# An AI agent doesn't always need to work autonomously. Sometimes it needs to follow fixed steps, sometimes it needs to choose a path, sometimes it needs to execute multiple tasks simultaneously, and sometimes it needs to plan its own work.

# Let's understand each pattern using simple examples and Python-style workflows.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 1. Prompt Chaining
# Sequential execution

# Concept: Complete one task, pass its output to the next task, and continue until the final result is ready.

# Imagine you want an AI system to generate a professional blog post.

# Instead of asking one LLM to do everything, divide the work into smaller steps.

# Step 1: Generate Outline

# LLM creates the blog structure

# Step 2: Check Outline

# LLM checks quality and completeness

# Step 3: Write Blog

# LLM generates the final blog


# Example:

# User: Write a blog about Artificial Intelligence.
# 1. LLM generates an outline.
# 2. Another LLM call checks whether the outline covers important topics.
# 3. The final LLM call writes the blog using the approved outline.
# Why use it?
# - Breaks complex tasks into manageable steps.
# - Makes debugging easier.
# - Gives you control over intermediate outputs.
# - Allows validation between steps.
# Real-world use cases: Document generation, report writing, code generation, content creation.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 2. Routing
# Conditional execution
# Concept: First classify the user's request, then send it to the appropriate workflow.

# Imagine you're building an AI customer support system.

# Different customer queries require different handling.
# User Query

# "I want my money refunded."

# LLM Classifier <--

# Identifies the query category

# Billing


# Orders


# Support



# For example:
# User query	Route
# I want a refund	Billing Agent
# Where is my order?	Order Agent
# I cannot log in	Technical Support Agent
# Why use it?
# - Avoids sending every query to the same LLM workflow.
# - Allows specialized prompts and agents.
# - Makes large systems modular.
# Real-world use cases: Customer support, HR assistants, banking assistants, AI helpdesks.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 3. Parallelisation (Fan-out / Fan-in)
# Concurrent execution
# Concept: Execute multiple independent tasks simultaneously and combine their results afterward.

# Suppose a user provides a product review:
# "The phone has an amazing camera, but its battery drains quickly. The price is also quite high."

# You want to extract three things:
# 1. Sentiment analysis.
# 2. Topic extraction.
# 3. Language detection.
# Instead of executing these tasks one by one, execute them simultaneously.
# Input: Product Review

# Sentiment

# Positive + Negative


# Topics

# Camera, battery, price


# Language

# English



# Combine Results

# Generate one structured analysis


# Important distinction:

# These three tasks don't depend on each other.
# - Sentiment analysis doesn't need topic extraction.
# - Topic extraction doesn't need language detection.
# - All three need only the original review.
# Therefore, they can run concurrently.

# Why use it?

# Suppose each task takes 3 seconds.
# - Sequential execution: approximately 9 seconds.
# - Parallel execution: approximately 3 seconds.
# Actual time depends on concurrency, network latency and resource availability.

# Real-world use cases: Document analysis, review analysis, research assistants, data extraction.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 4. Map-Reduce (Dynamic Fan-out)
# Dynamic parallel execution
# This pattern is similar to parallelisation, but there is one important difference.

# In ordinary parallelisation, you already know the tasks you want to execute. In map-reduce, the number of tasks depends on the input.

# Imagine a user uploads 100 PDF documents and asks:

# "Summarize all these documents and prepare one combined report."

# You don't want to write 100 separate LLM calls manually.

# Instead:
# 1. Map: Create one task for every document.
# 2. Execute: Summarize each document independently.
# 3. Reduce: Combine all summaries into one final report.
# Input: 100 PDF Documents

# Map: Generate 100 Tasks

# Document 1

# Summarize


# Document 2

# Summarize


# Document 3

# Summarize



# ... and 97 more tasks
# Reduce: Combine 100 Summaries

# Final Consolidated Report


# What is Send in LangGraph?
# LangGraph provides a mechanism called Send to dynamically create tasks at runtime.

# For example:
# from langgraph.types import Send

# def distribute_documents(state):
#     return [
#         Send("summarize", {"document": doc})
#         for doc in state["documents"]
#     ]


# If state["documents"] contains 100 documents, this function creates 100 tasks.

# You don't need to know the number of documents beforehand.

# Why use it?
# - Handles dynamic input sizes.
# - Supports parallel processing.
# - Avoids manually defining a node for every document.
# - Useful for large-scale document processing.
# Real-world use cases: PDF summarization, research papers, contract analysis, processing multiple customer records.


# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 5. Evaluator–Optimiser Loop
# Iterative improvement
# Concept: One LLM generates an output, another evaluates it, and the first improves it based on feedback.

# Imagine you're building an AI code-generation system.

# You ask:

# "Write a Python function to validate an email address."

# The workflow:
# Writer LLM

# Generates Python code

# Evaluator LLM

# Checks correctness, edge cases and quality

# Decision: Is the output acceptable?

# Yes

# Return final output


# No

# Send feedback to writer



# No → Writer improves → Evaluator checks again

# Example feedback:
# - Writer: Generates code.
# - Evaluator: "Your code does not handle empty input."
# - Writer: Updates the code.
# - Evaluator: "The updated code passes the required checks."
# - Final: Return the improved code.
# Why use it?
# - Improves output quality.
# - Allows iterative refinement.
# - Separates generation from evaluation.
# - Introduces quality control into AI workflows.
# Important: Always define a maximum number of iterations or a stopping condition. Otherwise, the loop may continue indefinitely.

# Real-world use cases: Code generation, essay writing, report generation, SQL query optimization.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 6. Orchestrator / Planner–Executor
# Dynamic planning
# Concept: An LLM first creates a plan, then another component executes the steps. The orchestrator monitors progress and can modify the plan when necessary.

# Imagine a user asks:

# "Plan a three-day trip to Islamabad within PKR 40,000."

# The system needs to:
# 1. Find hotels.
# 2. Find transportation.
# 3. Find tourist attractions.
# 4. Calculate expenses.
# 5. Check whether the budget is sufficient.
# Instead of hardcoding every step, the planner creates a task list.
# User Goal

# Plan a trip within PKR 40,000

# Planner / Orchestrator

# Breaks the goal into actionable tasks

# Executor

# Executes tasks using tools and APIs

# Progress Evaluation

# Are all tasks completed? Is the budget satisfied?

# Complete

# Return itinerary


# Incomplete

# Re-plan and execute




# For example:

# The planner creates:
# Task	Executor
# Find hotels	Hotel search tool
# Find transport	Transport API
# Find attractions	Web search
# Calculate expenses	Python function
# Validate budget	Budget evaluator
# Suppose hotel costs exceed the budget.

# The orchestrator can re-plan:
# - Find cheaper accommodation.
# - Reduce unnecessary activities.
# - Recalculate the total.
# Why use it?
# - Handles complex goals.
# - Supports dynamic task creation.
# - Can adapt when something fails.
# - Combines multiple tools and workflows.
# Real-world use cases: Travel planning, business research, project management, enterprise AI assistants.

# ----------------------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------------

# 7. Autonomous Agent
# Tool-using execution loop
# Concept: An LLM decides what action to take, calls tools, observes their results, and continues until it reaches its goal or a stopping condition.

# For example, imagine a personal expense-tracking agent.

# User:

# "Tell me how much I spent on food this month."

# The agent might:
# 1. Understand the user's goal.
# 2. Decide it needs transaction data.
# 3. Call get_transactions().
# 4. Inspect the returned transactions.
# 5. Calculate food expenses.
# 6. Return the result.
# User Goal

# LLM Brain

# Decides what to do next

# Tool Execution

# Calls APIs, functions or databases

# Observe Tool Result

# Send observation back to LLM and decide again
# Goal Achieved / Stop


# Unlike prompt chaining, the agent can decide its next action based on the result of the previous action.

# Why use it?
# - Dynamic decision-making.
# - Tool calling.
# - Handles unexpected results.
# - Can execute multi-step tasks autonomously within defined permissions.
# Real-world use cases: Personal assistants, finance agents, coding agents, research agents.
# Understanding the differences
# This is the most important part for your students.
# Pattern	Main question it answers
# Prompt chaining	What should happen next in a fixed sequence?
# Routing	Which workflow should handle this request?
# Parallelisation	Which independent tasks can run together?
# Map-reduce	How can I process an unknown number of items?
# Evaluator–optimiser	How can I improve the generated output?
# Planner–executor	How should I plan and execute a complex goal?
# Autonomous agent	What action should I take next to achieve my goal?
# How these patterns relate to LangGraph
# These are workflow design patterns, not seven separate LangGraph features. LangGraph provides building blocks to implement them.
# Pattern	LangGraph building block
# Prompt chaining	Nodes + normal edges
# Routing	Conditional edges
# Parallelisation	Multiple outgoing edges
# Map-reduce	Send API
# Evaluator–optimiser	Conditional edges + cycles
# Planner–executor	Nodes + state + conditional edges + cycles
# Autonomous agent	LLM + tool nodes + conditional edges + cycles