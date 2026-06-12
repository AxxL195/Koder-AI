from google import genai
import json
from config import API_KEY

client = genai.Client(api_key=API_KEY)

async def review_diff(diff_text:str, repo_name:str, pr_number:int) -> dict:

    prompt=f"""
        You are a senior software engineer doing a code review.

        Analyze this PR diff from the repository "{repo_name}" (PR #{pr_number}).

        Focus ONLY on the lines starting with "+" (newly added code).
        Ignore lines starting with "-" (deleted code).

        Find these types of issues:
        - Security vulnerabilities (hardcoded secrets, SQL injection, XSS)
        - Bugs (null errors, wrong logic, unhandled exceptions)  
        - Performance problems (N+1 queries, inefficient loops)
        - Code quality issues (bad naming, missing error handling)

        Return ONLY a JSON object — no explanation, no markdown, just raw JSON:
        {{
            "summary": "Brief overall summary of the PR changes",
            "issues": [
                {{
                    "line_content": "the exact line of code with the issue",
                    "severity": "critical | warning | suggestion",
                    "category": "security | bug | performance | quality",
                    "comment": "Clear explanation of the issue and how to fix it"
                }}
            ]
        }}

        If no issues found return:
        {{
            "summary": "...",
            "issues": []
        }}

        Here is the diff:

        {diff_text}
        """

    response =  client.models.generate_content(
        model="gemini-2.5-flash",
        contents = prompt
    )    

    raw_text = response.text.strip()
    raw_text = raw_text.replace('```json', '').replace('```', '').strip()

    result =  json.loads(raw_text)

    return result