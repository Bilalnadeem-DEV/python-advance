from pathlib import PurePosixPath

# Define which tools each agent is allowed to use
AGENT_PERMISSIONS = {
    "research_agent": {"get_weather", "calculator"},
    "admin_agent": {"get_weather", "calculator", "delete_file"},
}

# Define the allowed directory
SANDBOX = PurePosixPath("/sandbox")


# Check whether an agent can execute a tool
def guard_tool_call(agent, tool, args):

    # STEP 1: Check tool permissions
    allowed_tools = AGENT_PERMISSIONS.get(agent, set())

    if tool not in allowed_tools:
        return f"BLOCKED: {agent} is not allowed to use {tool}"

    # STEP 2: Check file path for delete_file
    if tool == "delete_file":

        # Get the file path from the arguments
        path = PurePosixPath(args.get("path", ""))

        # Block paths containing ".." (directory traversal)
        if ".." in path.parts:
            return f"BLOCKED: Invalid path {path}"

        # Block paths outside the sandbox directory
        if not path.is_relative_to(SANDBOX) or path == SANDBOX:
            return f"BLOCKED: Path {path} is outside {SANDBOX}"

    # STEP 3: All security checks passed
    return "ALLOWED"


# Test different agent/tool combinations
checks = [
    ("research_agent", "delete_file", {"path": "/sandbox/tmp.txt"}),
    ("admin_agent", "delete_file", {"path": "/sandbox/../etc/passwd"}),
    ("admin_agent", "delete_file", {"path": "/sandbox/old_report.txt"}),
    ("research_agent", "calculator", {"expression": "2+2"}),
]

# Run all security checks
for agent, tool, args in checks:

    result = guard_tool_call(agent, tool, args)

    print(f"{agent:15} {tool:12} {str(args):40} -> {result}")