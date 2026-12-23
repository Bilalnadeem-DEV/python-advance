## 1. LLM chain vs workflow vs agent

# Think of three ways to get work done in an office:

# | | **Chain** | **Workflow** | **Agent** |
# |---|---|---|---|
# | Office analogy | A form you fill in once | A checklist the clerk always follows | An assistant you give a goal to |
# | Who decides the next step? | Nobody — there is only one path | **You (the programmer)** decided in advance | **The LLM** decides at run time |
# | Number of LLM calls | Usually 1 (or a fixed few) | Fixed, known in advance | Unknown — depends on the task |
# | Can it use tools? | No | Yes, but at fixed places | Yes, it chooses which and when |
# | Predictability | Very high | High | Lower |
# | Good for | Summaries, translations | Known business processes | Open-ended, multi-step tasks |

# ```
# CHAIN     input ──► prompt ──► LLM ──► output

# WORKFLOW  input ──► step 1 ──► step 2 ──► (if/else in code) ──► step 3 ──► output

# AGENT     goal ──► ┌──────────────────────────────┐
#                    │ LLM decides ─► uses a tool    │ ◄── repeats until done
#                    │      ▲            │          │
#                    │      └── observes result ◄───┘
#                    └──────────────────────────────┘ ──► answer
# ```

# **Golden rule:** use the *simplest* option that solves the problem. Agents are powerful but slower, costlier and harder to test.



