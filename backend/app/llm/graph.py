"""Per-entry analysis as a LangGraph graph:
extract → route → (the agents the route planned, one at a time) → finalize.
Agents run sequentially on purpose: one GPU, one model call at a time."""
import time
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.llm.prompts import CONCERN_NOTE, coach_messages, extract_messages
from app.llm.providers import call_structured, call_text
from app.llm.schemas import Extraction, clean_extraction

AGENTS = ["concern_note", "encourage", "habit_coach", "obstacles"]


class AnalysisState(TypedDict, total=False):
    text: str
    habits: list[dict]
    provider: str  # "local" or "gemini": what the user chose
    extraction: dict
    plan: list[str]  # agents the router chose
    sections: dict[str, str]  # agent name → text shown in the UI
    agents_run: list[str]
    nodes: list[dict]  # per node: which provider and model actually answered, and how long it took
    analysis: dict  # the final document stored on the entry


def plan_agents(extraction: dict) -> list[str]:
    """The router. A pure function of the extraction: easy to test, no LLM involved."""
    plan = []
    if any(c["severity"] == "high" for c in extraction["concerns"]):
        plan.append("concern_note")
    plan.append("encourage")
    if any(h["status"] == "broken" for h in extraction["habits"]):
        plan.append("habit_coach")
    if extraction["negatives"]:
        plan.append("obstacles")
    return plan


def _done(state: AnalysisState, node: str, used: dict, started: float) -> dict:
    """State update shared by every node: note that it ran and who answered."""
    record = {"node": node, "seconds": round(time.perf_counter() - started, 1), **used}
    return {"agents_run": state.get("agents_run", []) + [node], "nodes": state.get("nodes", []) + [record]}


async def extract(state: AnalysisState) -> dict:
    started = time.perf_counter()
    messages = extract_messages(state["text"], state["habits"])
    result, used = await call_structured("extractor", messages, Extraction, state["provider"])
    return {"extraction": clean_extraction(result, state["habits"]), **_done(state, "extract", used, started)}


def route(state: AnalysisState) -> dict:
    return {"plan": plan_agents(state["extraction"]), "sections": {}}


def next_step(state: AnalysisState) -> str:
    """Conditional edge: the first planned agent that hasn't run yet, else finalize."""
    for agent in state["plan"]:
        if agent not in state["agents_run"]:
            return agent
    return "finalize"


def coach_node(kind: str):
    async def node(state: AnalysisState) -> dict:
        started = time.perf_counter()
        text, used = await call_text("coach", coach_messages(kind, state["extraction"]), state["provider"])
        return {"sections": {**state["sections"], kind: text}, **_done(state, kind, used, started)}

    return node


def concern_note(state: AnalysisState) -> dict:
    # Static text, no LLM: for a real risk, the wording must be calm and predictable.
    used = {"provider": "none", "model": "static text"}
    return {"sections": {**state["sections"], "concern_note": CONCERN_NOTE}, **_done(state, "concern_note", used, time.perf_counter())}


def finalize(state: AnalysisState) -> dict:
    analysis = {**state["extraction"], "sections": state["sections"], "agents_run": state["agents_run"], "nodes": state["nodes"]}
    return {"analysis": analysis}


def build_graph():
    graph = StateGraph(AnalysisState)
    graph.add_node("extract", extract)
    graph.add_node("route", route)
    graph.add_node("concern_note", concern_note)
    for kind in ("encourage", "habit_coach", "obstacles"):
        graph.add_node(kind, coach_node(kind))
    graph.add_node("finalize", finalize)

    graph.add_edge(START, "extract")
    graph.add_edge("extract", "route")
    for source in ["route", *AGENTS]:
        graph.add_conditional_edges(source, next_step, [*AGENTS, "finalize"])
    graph.add_edge("finalize", END)
    return graph.compile()


GRAPH = build_graph()


async def analyze(text: str, habits: list[dict], provider: str) -> dict:
    state = await GRAPH.ainvoke({"text": text, "habits": habits, "provider": provider, "agents_run": [], "nodes": []})
    return state["analysis"]
