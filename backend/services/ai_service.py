from google import genai
import json
from config import API_KEY

client = genai.Client(api_key=API_KEY)

async def review_diff(diff_text:str, repo_name:str, pr_number:int) -> dict:

    prompt = f"""
        You are a senior software engineer doing a code review.

        Analyze this PR diff from "{repo_name}" (PR #{pr_number}).

        The diff format includes file paths (after "diff --git a/...") and 
        line numbers (in "@@ -old,count +new,count @@" headers).

        For each "+" line with an issue, determine:
        - which file it's in (file_path)
        - its line number in the NEW file (line_number)
        → count from the "+new_start" number in the @@ header,
            incrementing for each line after it (including unchanged context lines,
            but only "+" and unchanged lines count, skip "-" lines)

        Focus ONLY on "+" (added) lines. Ignore "-" (deleted) lines.

        Return ONLY raw JSON, no markdown:
        {{
            "summary": "Brief overall summary",
            "issues": [
                {{
                    "file_path": "auth/jwt.py",
                    "line_number": 14,
                    "severity": "critical | warning | suggestion",
                    "category": "security | bug | performance | quality",
                    "comment": "Explanation and fix suggestion"
                }}
            ]
        }}

        If no issues: {{"summary": "...", "issues": []}}

        Diff:
        {diff_text}
        """

    try:
        response =  client.models.generate_content(
        model="gemini-2.5-flash",
        contents = prompt
        )
    except Exception as e:
        print(f"Gemini error: {e}")
        return {
            "summary": "AI review unavailable",
            "issues": []
        }

    raw_text = response.text.strip()
    raw_text = raw_text.replace('```json', '').replace('```', '').strip()

    result =  json.loads(raw_text)

    return result