
import os
from typing import Literal

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langgraph.graph import StateGraph, START, END

from app.core.config import settings
from app.rag.state import AgentState, RouteDecision
from app.rag.vectorstore import get_retriever


# Check API keys
if not settings.GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

if not settings.TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from .env")

os.environ["TAVILY_API_KEY"] = settings.TAVILY_API_KEY


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=settings.GROQ_API_KEY,
)


# Router uses structured output
router_llm = llm.with_structured_output(
    RouteDecision,
    method="json_mode"
)

# Grader uses normal text output to avoid JSON parsing errors
grader_llm = llm


# Initialize web search
web_search = TavilySearch(
    max_results=5,
    topic="general",
    include_answer=True,
    include_raw_content=False,
)


# Initialize retriever
retriever = get_retriever()
MAX_RETRIES = 1


# Normalize grader response
def normalize_grade(raw_grade: str) -> str:
    grade = raw_grade.strip().lower()

    if grade.startswith("good"):
        return "good"

    if grade.startswith("weak"):
        return "weak"

    if "insufficient" in grade or "irrelevant" in grade:
        return "weak"

    if "sufficient" in grade or "relevant" in grade:
        return "good"

    return "weak"


# 1. Route question
def route_question(state: AgentState):
    prompt = f"""
    Decide whether this question should be answered
    using the private knowledge base or directly.

    Choose "kb" for questions that may need knowledge
    base information.

    Choose "direct" for greetings and general conversation.

    Question: {state["question"]}

    Return valid JSON with the key "route".
    Example: {{"route": "kb"}}
    """

    decision = router_llm.invoke(prompt)

    print("[Router]", decision.route)

    return {
        "current_query": state["question"],
        "source_used": decision.route,
    }


def route_after_router(state: AgentState) -> Literal[
    "retrieve_kb",
    "direct_answer"
]:
    if state["source_used"] == "kb":
        return "retrieve_kb"

    return "direct_answer"


# 2. Retrieve documents from Pinecone
def retrieve_kb(state: AgentState):
    print("[KB Retrieval] Query:", state["current_query"])

    documents = retriever.invoke(state["current_query"])

    print("[KB Retrieval] Documents retrieved:", len(documents))

    return {"kb_docs": documents}


# 3. Grade knowledge base evidence
def grade_kb_evidence(state: AgentState):
    context = "\n\n".join(
        doc.page_content for doc in state["kb_docs"]
    )

    prompt = f"""
    Evaluate whether the retrieved evidence can answer the question.

    Question: {state["question"]}

    Evidence:
    {context}

    Output exactly one word:
    GOOD if the evidence is sufficient and relevant.
    WEAK if the evidence is insufficient or irrelevant.

    Do not explain. Output only GOOD or WEAK.
    """

    result = grader_llm.invoke(prompt)
    grade = normalize_grade(result.content)

    print("[KB Grader]", grade)

    return {"kb_grade": grade}


def decide_after_kb_grade(state: AgentState) -> Literal[
    "generate_from_kb",
    "search_web"
]:
    if state["kb_grade"] == "good":
        return "generate_from_kb"

    return "search_web"


# 4. Search the web using Tavily
def search_web(state: AgentState):
    print("[Tavily Search] Query:", state["current_query"])

    result = web_search.invoke({
        "query": state["current_query"]
    })

    if isinstance(result, dict):
        web_text = f"Answer: {result.get('answer', '')}\n\n"

        for item in result.get("results", []):
            web_text += (
                f"Title: {item.get('title', '')}\n"
                f"URL: {item.get('url', '')}\n"
                f"Content: {item.get('content', '')}\n\n"
            )
    else:
        web_text = str(result)

    print("[Tavily Search] Result characters:", len(web_text))

    return {
        "web_results": web_text,
        "source_used": "web",
    }


# 5. Grade web evidence
def grade_web_evidence(state: AgentState):
    prompt = f"""
    Evaluate whether the web search results can answer
    the user's question.

    Question: {state["question"]}

    Evidence:
    {state["web_results"]}

    Output exactly one word:
    GOOD if the evidence is sufficient and relevant.
    WEAK if the evidence is insufficient or irrelevant.

    Do not explain. Output only GOOD or WEAK.
    """

    result = grader_llm.invoke(prompt)
    grade = normalize_grade(result.content)

    print("[Web Grader]", grade)

    return {"web_grade": grade}


def decide_after_web_grade(state: AgentState) -> Literal[
    "generate_from_web",
    "rewrite_query",
    "answer_insufficient"
]:
    if state["web_grade"] == "good":
        return "generate_from_web"

    if state["retry_count"] < MAX_RETRIES:
        return "rewrite_query"

    return "answer_insufficient"


# 6. Rewrite query if evidence is weak
def rewrite_query(state: AgentState):
    prompt = f"""
    Rewrite this question into a clearer and more specific
    search query.

    Original question: {state["question"]}
    Previous query: {state["current_query"]}

    Preserve the original meaning.
    Return only the rewritten query.
    """

    response = llm.invoke(prompt)
    rewritten_query = response.content.strip()

    print("[Query Rewrite]", rewritten_query)

    return {
        "current_query": rewritten_query,
        "retry_count": state["retry_count"] + 1,
    }


# 7. Generate answer from private knowledge base
def generate_from_kb(state: AgentState):
    context = "\n\n".join(
        doc.page_content for doc in state["kb_docs"]
    )

    prompt = f"""
    Answer the user's question using ONLY the context below.

    If the context does not contain the answer,
    say so. Do not invent information.

    Question: {state["question"]}

    Context:
    {context}

    Provide a clear and helpful answer.
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "source_used": "private_kb",
    }


# 8. Generate answer from web evidence
def generate_from_web(state: AgentState):
    prompt = f"""
    Answer the user's question using the web search evidence.

    Do not invent facts.
    Include useful source URLs when available.

    Question: {state["question"]}

    Web evidence:
    {state["web_results"]}

    Provide a clear and helpful answer.
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "source_used": "web_search",
    }


# 9. Direct answer for general conversation
def direct_answer(state: AgentState):
    response = llm.invoke(state["question"])

    return {
        "answer": response.content,
        "source_used": "direct",
    }


# 10. Insufficient evidence response
def answer_insufficient(state: AgentState):
    return {
        "answer": (
            "I couldn't find enough reliable information "
            "in the knowledge base or web search results "
            "to answer this question confidently."
        ),
        "source_used": "insufficient_evidence",
    }


# Build LangGraph workflow
workflow = StateGraph(AgentState)

workflow.add_node("route_question", route_question)
workflow.add_node("retrieve_kb", retrieve_kb)
workflow.add_node("grade_kb_evidence", grade_kb_evidence)
workflow.add_node("search_web", search_web)
workflow.add_node("grade_web_evidence", grade_web_evidence)
workflow.add_node("rewrite_query", rewrite_query)
workflow.add_node("generate_from_kb", generate_from_kb)
workflow.add_node("generate_from_web", generate_from_web)
workflow.add_node("direct_answer", direct_answer)
workflow.add_node("answer_insufficient", answer_insufficient)

workflow.add_edge(START, "route_question")

workflow.add_conditional_edges(
    "route_question",
    route_after_router
)

workflow.add_edge("retrieve_kb", "grade_kb_evidence")

workflow.add_conditional_edges(
    "grade_kb_evidence",
    decide_after_kb_grade
)

workflow.add_edge("search_web", "grade_web_evidence")

workflow.add_conditional_edges(
    "grade_web_evidence",
    decide_after_web_grade
)

workflow.add_edge("rewrite_query", "retrieve_kb")

workflow.add_edge("generate_from_kb", END)
workflow.add_edge("generate_from_web", END)
workflow.add_edge("direct_answer", END)
workflow.add_edge("answer_insufficient", END)


# Compile graph
app = workflow.compile()


# Main function called by FastAPI
def ask_agent(question: str):
    initial_state = {
        "question": question,
        "current_query": question,
        "kb_docs": [],
        "web_results": "",
        "kb_grade": "",
        "web_grade": "",
        "answer": "",
        "source_used": "",
        "retry_count": 0,
    }

    result = app.invoke(initial_state)

    return {
        "answer": result["answer"],
        "source": result["source_used"],
    }
