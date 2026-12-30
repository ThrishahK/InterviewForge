
from app.services.ai.groq_client import client


def generate_question(
    prev_answer: str = "",
    state: dict = None,
):
    if state is None:
        state = {}

    role = state.get("role", "Software Engineer")
    experience = state.get("experience_level", "Beginner")
    resume = state.get("resume_context")
    history = state.get("conversation_history", [])
    previous_questions = state.get("question_history", [])

    # Build resume context if available
    resume_info = ""

    if resume:
        resume_info = f"""
Candidate resume analysis:
{resume}
"""

    # First question
    if not history and not prev_answer.strip():
        return (
            f"Let's begin. Could you briefly introduce yourself "
            f"and explain your interest in the {role} role?"
        )

    prompt = f"""
You are an experienced technical interviewer conducting
a realistic interview.

Candidate role: {role}
Experience level: {experience}

{resume_info}

Previous interview conversation:
{history}

Latest candidate answer:
{prev_answer}

Questions already asked:
{previous_questions}

Your task:
Generate exactly ONE next interview question.

Rules:
1. Base the question primarily on the candidate's latest answer.
2. Ask a meaningful follow-up that explores something
   the candidate mentioned.
3. Never repeat a previously asked question.
4. Consider the candidate's role and experience level.
5. Adjust difficulty to the candidate's demonstrated knowledge.
6. If the candidate mentions a project, explore its
   technical decisions, implementation or challenges.
7. If the candidate has no practical experience,
   transition naturally to role-related fundamentals.
8. If the answer is irrelevant or unclear, politely
   redirect toward the interview topic.
9. Avoid asking generic questions repeatedly.
10. Ask only ONE question.
11. Return only the question, without explanations.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You are a professional, adaptive technical interviewer."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.5,
        max_tokens=200,
    )

    question = response.choices[0].message.content

    if not question:
        raise ValueError("Question generator returned an empty response.")

    question = question.strip()

    # Basic duplicate check
    normalized_question = question.lower().rstrip("?.! ")

    for previous in previous_questions:
        if normalized_question == previous.lower().rstrip("?.! "):
            raise ValueError("Generated question was repeated. Try again.")

    return question
