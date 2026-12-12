from src.utils import FishingNetController


SCRIPT = [
    {"net_size": 20, "offers": {"crab": 5, "octopus": 4, "fish": 3}, "display_order": ["crab", "octopus", "fish"]},
    {"offers": {"crab": 5, "octopus": 7, "fish": 3}, "display_order": ["crab", "octopus", "fish"]},
    {"offers": {"crab": -2, "octopus": 9, "fish": 4}, "display_order": ["octopus", "crab", "fish"]},
    {"offers": {"crab": 10, "octopus": 5, "fish": 2}, "display_order": ["octopus", "crab", "fish"]},
    {"offers": {"crab": 12, "octopus": 7, "fish": 1}, "display_order": ["octopus", "crab", "fish"]},
    {"net_size": 18, "offers": {"crab": 4, "octopus": 6, "fish": 5}, "display_order": ["fish", "octopus", "crab"]},
]


def test_scripted_goal_state_machine() -> None:
    controller = FishingNetController(schedule_mode="scripted", scripted_trials=SCRIPT)
    outcomes = []
    plans = []
    for trial in range(len(SCRIPT)):
        plan = controller.next_trial(session_trial=trial, total_trials=len(SCRIPT))
        plans.append(plan)
        outcomes.append(controller.apply_choice(plan, "1"))

    assert [row["choice_type"] for row in outcomes[:5]] == [
        "initial",
        "persistence",
        "abandonment",
        "persistence",
        "persistence",
    ]
    assert outcomes[2]["abandoned_quantity"] == 10
    assert outcomes[4]["goal_completed"] is True
    assert outcomes[4]["points_after"] == 1
    assert plans[5].goal_started is True
    assert plans[5].goal_index == 2
    assert plans[5].accumulated == 0


def test_negative_offer_never_reduces_net_below_zero() -> None:
    script = [
        {"net_size": 20, "offers": {"crab": -5, "octopus": 1, "fish": 1}, "display_order": ["crab", "octopus", "fish"]}
    ]
    controller = FishingNetController(schedule_mode="scripted", scripted_trials=script)
    plan = controller.next_trial(session_trial=0, total_trials=1)
    outcome = controller.apply_choice(plan, "1")
    assert outcome["accumulated_after"] == 0


def test_stochastic_schedule_is_seed_reproducible() -> None:
    left = FishingNetController(seed=42)
    right = FishingNetController(seed=42)
    left_plan = left.next_trial(session_trial=0, total_trials=10)
    right_plan = right.next_trial(session_trial=0, total_trials=10)
    assert left_plan.net_size == right_plan.net_size
    assert left_plan.offers == right_plan.offers
    assert left_plan.display_order == right_plan.display_order


def test_timeout_preserves_progress_and_excludes_revisit_denominator():
    from src.utils import summarize_trials

    controller = FishingNetController(schedule_mode="scripted", scripted_trials=SCRIPT)
    rows = []
    for i, key in enumerate(["1", None, "2", "1"]):
        plan = controller.next_trial(session_trial=i, total_trials=4)
        rows.append(controller.apply_choice(plan, key))
    assert rows[1]["choice_type"] == "timeout"
    assert rows[1]["accumulated_after"] == 5 and rows[1]["chosen_good"] is None
    assert rows[2]["choice_type"] == "persistence" and rows[2]["accumulated_after"] == 3
    assert rows[3]["abandoned_quantity"] == 3
    summary = summarize_trials(rows)
    assert summary["persistence_rate"] == summary["abandonment_rate"] == 0.5
    assert summarize_trials(rows[:2])["persistence_rate"] is None


def test_formal_and_fixture_profiles():
    from pathlib import Path
    import yaml

    folder = Path(__file__).resolve().parents[1] / "config"
    formal = yaml.safe_load((folder / "config.yaml").read_text(encoding="utf8"))
    assert formal["task"]["total_trials"] == 100
    assert formal["controller"]["schedule_mode"] == "stochastic"
    for profile in ("qa", "scripted_sim", "sampler_sim"):
        config = yaml.safe_load((folder / f"config_{profile}.yaml").read_text(encoding="utf8"))
        assert config["controller"]["scripted_trials"] == SCRIPT
        assert config["task"]["total_trials"] == len(SCRIPT)
        for field in ("timing", "stimuli", "triggers"):
            assert config[field] == formal[field]
    task = formal["task"]
    assert task["creature_x"] + 32 < task["offer_zero_x"] - task["offer_max_width"]
    assert task["overall_seed"] == formal["controller"]["seed"]
    controller = FishingNetController.from_dict(formal["controller"])
    for i in range(100):
        plan = controller.next_trial(session_trial=i, total_trials=100)
        assert plan.trials_remaining == 100 - i
        assert set(plan.display_order) == set(plan.offers)
        controller.apply_choice(plan, str(i % 3 + 1))


def test_impossible_filter_rejected():
    import pytest
    controller = FishingNetController(feasible_min_trials=100, feasible_max_trials=1)
    with pytest.raises(ValueError, match="feasible"):
        controller.next_trial(session_trial=0, total_trials=1)
