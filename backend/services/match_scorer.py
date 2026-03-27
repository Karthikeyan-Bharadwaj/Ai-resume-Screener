import json
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from models.schemas import MatchResult
from config import LLM_MODEL, require_google_api_key


MATCH_PROMPT = """You are an expert resume screener and hiring consultant. Analyze the following resume against the job description and provide a detailed assessment.

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

Respond ONLY with valid JSON in this exact format (no other text, no markdown):
{{
    "score": <integer 0-100 representing match percentage>,
    "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
    "gaps": ["<gap 1>", "<gap 2>", "<gap 3>"],
    "insights": ["<insight 1>", "<insight 2>"],
    "assessment": "<2-3 sentence overall assessment>"
}}

Scoring guidelines:
- 90-100: Excellent match, meets all requirements
- 70-89: Good match, meets most requirements
- 50-69: Moderate match, meets some requirements
- 30-49: Weak match, significant gaps
- 0-29: Poor match, minimal relevance

Be specific in strengths, gaps, and insights. Reference actual skills and requirements.
"""


def calculate_match(resume_text: str, jd_text: str) -> MatchResult:
    """Calculate match score between resume and job description.

    Uses Gemini to analyze resume content against job requirements
    and return structured scoring with strengths, gaps, and insights.

    Args:
        resume_text: Full text of the candidate's resume.
        jd_text: Full text of the job description.

    Returns:
        MatchResult with score, strengths, gaps, insights, and assessment.
    """
    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=require_google_api_key(),
        temperature=0.2,
        convert_system_message_to_human=True,
    )

    prompt = MATCH_PROMPT.format(
        resume_text=resume_text[:4000],  # Limit to avoid token overflow
        jd_text=jd_text[:2000],
    )

    try:
        response = llm.invoke(prompt)
        response_text = (
            response.content
            if isinstance(response.content, str)
            else str(response.content)
        )
        response_text = response_text.strip()

        # Try to extract JSON from the response
        # Handle potential markdown code blocks
        json_match = re.search(r"\{[\s\S]*\}", response_text)
        if json_match:
            result_data = json.loads(json_match.group())
        else:
            result_data = json.loads(response_text)

        return MatchResult(
            score=max(0, min(100, int(result_data.get("score", 50)))),
            strengths=result_data.get("strengths", [])[:5],
            gaps=result_data.get("gaps", [])[:5],
            insights=result_data.get("insights", [])[:3],
            assessment=result_data.get(
                "assessment", "Assessment could not be generated."
            ),
        )

    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"Error parsing match result: {e}")
        return MatchResult(
            score=50,
            strengths=["Resume content detected"],
            gaps=["Could not fully analyze - please try again"],
            insights=["Analysis encountered a parsing issue"],
            assessment="The resume was received but automated analysis encountered an error. Please try uploading again.",
        )
