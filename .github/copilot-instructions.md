# GitHub Copilot Instructions for LEGO Agent Project

## Project Context
This is a Google Agent Development Kit (ADK) project for creating LEGO auction listings for Allegro platform using custom API tools.

## Critical Rules - ALWAYS Follow

### 1. ⚠️ VERIFY API SIGNATURES BEFORE USE
**Before using ANY Google ADK class or function:**
- Check the official Google ADK documentation first
- Use `mcp_exa_get_code_context_exa` to find real examples
- Do NOT assume parameters based on other frameworks (LangChain, etc.)
- Test with minimal code before implementing fully

### 2. 🔧 Google ADK `FunctionTool` - Correct Usage

**CORRECT:**
```python
from google.adk.tools import FunctionTool

def my_function(param: str) -> dict:
    """
    This docstring becomes the tool description for the LLM.
    
    The agent will see this description to understand what the tool does.
    
    Args:
        param: Parameter description
        
    Returns:
        dict: Return value description
    """
    return {"result": "value"}

# FunctionTool accepts ONLY the func parameter
tool = FunctionTool(func=my_function)

# Tool name: automatically from func.__name__ → "my_function"
# Tool description: automatically from func.__doc__ → the docstring above
```

**WRONG - DO NOT DO THIS:**
```python
tool = FunctionTool(
    func=my_function,
    name="custom_name",     # ❌ This parameter does NOT exist!
    description="..."       # ❌ This parameter does NOT exist!
)
```

**Why:** 
- `FunctionTool.__init__()` accepts **ONLY** the `func` parameter
- Tool **name** comes automatically from `func.__name__`
- Tool **description** comes automatically from `func.__doc__` (the docstring)
- Any other parameter will cause: `TypeError: FunctionTool.__init__() got an unexpected keyword argument`

**How to Set Description:**
Write a comprehensive docstring in your function! The agent uses this to understand the tool.

### 3. 📚 Documentation Sources - Check in This Order

1. **Official Google ADK Docs**: https://google.github.io/adk-docs/
2. **Google ADK GitHub Examples**: https://github.com/google/adk-python
3. **Use code context tool**: 
   ```python
   mcp_exa_get_code_context_exa(
       query="Google ADK [specific feature] examples",
       tokensNum=5000
   )
   ```
4. **Check existing working code in this project**

### 4. 🚫 Never Create Test Scripts

**IMPORTANT: User will test manually.**

**DO NOT create:**
- ❌ Test scripts (e.g., `test_*.py`, `verify_*.py`, `check_*.py`)
- ❌ Scripts that run commands and show output
- ❌ Scripts that verify implementations
- ❌ Demo scripts unless explicitly requested

**Instead:**
- ✅ Implement the requested feature
- ✅ Explain how to test it manually
- ✅ Show example commands to run
- ✅ Document expected behavior
- ✅ Let user verify the implementation themselves

**Example - DO THIS:**
```markdown
## How to Test Manually

Run in terminal:
\`\`\`bash
python example_usage.py
\`\`\`

Or test in Python REPL:
\`\`\`python
from module import function
result = function("test")
print(result)
\`\`\`

Expected output: ...
```

**Example - DON'T DO THIS:**
```python
# ❌ Don't create test_implementation.py
# ❌ Don't create verify_setup.py
# ❌ Don't create check_agent.py
```

### 5. 🚫 Never Assume Cross-Framework Patterns

Different frameworks have different APIs:
- **LangChain** uses: `Tool(name=..., func=..., description=...)`
- **Google ADK** uses: `FunctionTool(func=..., description=...)`  # No name!
- **Semantic Kernel** uses: Different pattern entirely

**Always verify the specific framework's API.**

### 6. 📝 When Uncertain - Research First

If you're unsure about a parameter or method:
1. Stop and research
2. Use `mcp_exa_get_code_context_exa` to find real examples
3. Check official documentation
4. Look for existing usage in the project
5. Only then implement

**Say**: "Let me verify the correct API first" rather than assuming.

## Project-Specific Guidelines

### Google ADK Agent Creation
```python
from google.adk.agents import Agent
from google.adk.tools import FunctionTool

# Correct agent setup
agent = Agent(
    model='gemini-2.5-flash',        # Model name
    name='agent_name',               # Agent identifier
    description='Agent purpose',     # What agent does
    instruction='Agent instructions', # How agent behaves
    tools=[list_of_function_tools]   # List of FunctionTool objects
)
```

### LEGO API Tools Pattern
```python
# Our custom tools return Dict[str, Any] with consistent structure:
result = {
    "found": bool,           # Whether operation succeeded
    "error": str,            # Error message if found=False
    # ... other data fields
}
```

### Environment Variables
```python
# Always use os.getenv() with fallback messaging
api_key = os.getenv("API_KEY_NAME")
if not api_key:
    return {
        "found": False,
        "error": "API_KEY_NAME not set in environment. Get it at: [URL]"
    }
```

## Common Mistakes to Avoid

### ❌ WRONG: Assuming parameter names
```python
FunctionTool(
    func=my_func,
    name="custom",     # ❌ Doesn't exist
    label="Tool",      # ❌ Doesn't exist
    tool_name="x"      # ❌ Doesn't exist
)
```

### ✅ CORRECT: Use only documented parameters
```python
FunctionTool(
    func=my_func,
    description="What this tool does"  # Only this is optional
)
```

### ❌ WRONG: Not checking API responses
```python
result = api_call()
return result['data']  # ❌ What if 'data' key doesn't exist?
```

### ✅ CORRECT: Always handle errors
```python
result = api_call()
if result.get("found"):
    return result.get('data', {})
else:
    return {"error": result.get("error", "Unknown error")}
```

## Implementation Completion Checklist

Before marking implementation complete:
1. ✅ Verify code syntax is correct
2. ✅ Check imports are properly structured
3. ✅ Use `get_errors` tool to check for linting/syntax errors
4. ✅ Document how the user can test manually
5. ✅ Provide example commands or code snippets for testing
6. ✅ Explain expected behavior and output

**DO NOT:**
- ❌ Create test scripts to verify your implementation
- ❌ Run commands in terminal to check your work
- ❌ Create verification or validation scripts

**User will test manually - just document how!**

## Error Message Interpretation

When you see:
```
TypeError: __init__() got an unexpected keyword argument 'name'
```

This means:
- You passed a parameter that doesn't exist
- Check the official documentation for correct parameters
- Don't assume based on other frameworks

## Documentation Comments

When writing docstrings:
```python
def my_function(param: str) -> Dict[str, Any]:
    """
    Brief description.
    
    Args:
        param: Description of parameter (include type and format)
    
    Returns:
        Dictionary containing:
        - key1 (type): Description
        - key2 (type): Description
        
    Example:
        >>> result = my_function("value")
        >>> print(result['key1'])
    """
```

## Version Information

- **Python**: 3.11+
- **Google ADK**: 1.19.0+
- **Key Dependencies**: requests, python-dotenv

## Deliverables - Focus on Documentation

When completing a task:

### ✅ DO Provide:
1. **Implementation** - The actual code changes
2. **Documentation** - How to use the new feature
3. **Manual Testing Guide** - Commands and steps for user to test
4. **Examples** - Code snippets showing usage
5. **Expected Results** - What should happen when working correctly

### ❌ DON'T Create:
1. **Test Scripts** - User will test manually
2. **Verification Scripts** - User doesn't want these
3. **Setup Check Scripts** - Document instead
4. **Validation Tools** - Just explain how to validate

### Example Good Deliverable:
```markdown
## Implementation Complete

### Changes Made:
- Updated `file.py` to add feature X
- Modified `config.py` to support Y

### How to Test:
1. Run: `python example_usage.py`
2. Or in Python REPL:
   ```python
   from module import feature
   result = feature.do_something()
   ```
3. Expected: Should see output "Success!"

### Files Modified:
- `/path/to/file.py` - Added feature X
- `/path/to/config.py` - Updated configuration
```

## When in Doubt

1. **Stop** - Don't guess
2. **Research** - Check official docs
3. **Verify** - Use code context tools
4. **Document** - Explain how user can test
5. **Clarify** - Ask if you need more information

## Remember

> "Implement, document, and let the user test. Don't create test scripts - they'll verify manually."

> "It's better to say 'I need to verify this' than to deliver broken code based on assumptions."

---

**Last Updated**: November 22, 2025

**Key Lessons Learned**:
1. Always verify Google ADK-specific APIs against official documentation, not assumptions from other frameworks
2. **Never create test scripts** - user prefers to test manually
3. Focus on clear documentation and testing guides instead of automated verification scripts

