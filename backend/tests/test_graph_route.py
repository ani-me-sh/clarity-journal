from app.llm.graph import next_step, plan_agents


def extraction(habits=(), negatives=(), concerns=()):
    return {
        "habits": [{"name": f"h{i}", "status": s} for i, s in enumerate(habits)],
        "negatives": list(negatives),
        "concerns": [{"text": "x", "severity": s} for s in concerns],
    }


def test_good_day_only_encourages():
    assert plan_agents(extraction(habits=["kept", "not_mentioned"])) == ["encourage"]


def test_broken_habit_adds_habit_coach():
    assert plan_agents(extraction(habits=["kept", "broken"])) == ["encourage", "habit_coach"]


def test_negatives_add_obstacles():
    assert plan_agents(extraction(negatives=["tired"])) == ["encourage", "obstacles"]


def test_only_high_severity_adds_concern_note():
    assert "concern_note" not in plan_agents(extraction(concerns=["low"]))
    assert plan_agents(extraction(concerns=["high"]))[0] == "concern_note"


def test_next_step_walks_the_plan_then_finalizes():
    state = {"plan": ["encourage", "obstacles"], "agents_run": ["extract"]}
    assert next_step(state) == "encourage"
    state["agents_run"].append("encourage")
    assert next_step(state) == "obstacles"
    state["agents_run"].append("obstacles")
    assert next_step(state) == "finalize"
