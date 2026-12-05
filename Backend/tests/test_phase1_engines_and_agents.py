"""Phase 1 tests: 5 specialist agents & 5 shared intelligence engines."""
from app.agents.adaptive_agent import AdaptiveIntelligenceAgent, ContextualLinUCBBandit, compute_attack_reward
from app.agents.critic_agent import CriticVerificationAgent
from app.agents.scout_agent import ScoutAgent
from app.agents.strategist_agent import BattleTacticianAgent
from app.agents.upgrade_agent import UpgradeEconomyAgent
from app.intelligence.knowledge.engine import GameKnowledgeEngine
from app.intelligence.rules.engine import RulesEngine
from app.intelligence.statistics.engine import StatisticalEngine
from app.schemas.intelligence_engines import AgentEnvelope


def _assert_envelope_and_explanation(env: AgentEnvelope):
    assert env.agent_name
    assert env.status in ("completed", "completed_with_warnings", "failed")
    assert env.execution_time_ms >= 0
    assert env.explanation.agent_name == env.agent_name
    assert env.explanation.decision
    assert env.explanation.recommendation
    assert env.explanation.confidence_type in (
        "model_confidence", "rule_based_score", "estimated_confidence", "statistical_confidence"
    )


def test_rules_engine_hard_constraints_army_and_spell_capacity():
    rules = RulesEngine()
    # TH7 max army cap = 200, max spell cap = 6; Electro Dragon requires TH11
    evals = rules.validate_strategy(
        town_hall_level=7,
        troop_composition={"Electro Dragon": 8},  # 240 housing + locked at TH7
        spells={"Rage": 4},                      # 8 spell housing > 6
        heroes=["Archer Queen"],                 # min TH9
        has_steps=False,
    )
    assert rules.has_hard_violations(evals) is True
    by_id = {e.rule_id: e for e in evals}
    assert by_id["RULE_TROOP_TH_RESTRICTION"].status == "failed"
    assert by_id["RULE_ARMY_CAPACITY"].status == "failed"
    assert by_id["RULE_SPELL_CAPACITY_AND_TH"].status == "failed"
    assert by_id["RULE_HERO_AND_SIEGE_TH"].status == "failed"
    assert by_id["RULE_INPUT_COMPLETENESS"].status == "failed"


def test_scout_agent_dbscan_and_honesty():
    # Manual structures (not mock)
    env = ScoutAgent().analyze(
        enemy_base={
            "town_hall_level": 12,
            "known_defenses": [
                {"type": "Eagle Artillery", "x": 0.50, "y": 0.48},
                {"type": "Inferno Tower", "x": 0.45, "y": 0.52},
                {"type": "X-Bow", "x": 0.54, "y": 0.50},
                {"type": "Air Defense", "x": 0.30, "y": 0.30},
            ],
        }
    )
    _assert_envelope_and_explanation(env)
    assert env.is_mock is False
    assert env.source == "manual"
    assert len(env.output["defensive_clusters"]) >= 1
    assert env.output["defensive_clusters"][0]["method"] == "sklearn_dbscan"
    assert len(env.output["candidate_entry_points"]) == 3

    # Missing structures handled honestly
    empty_env = ScoutAgent().analyze(enemy_base={"town_hall_level": 10})
    assert empty_env.output["missing_information"]


def test_battle_tactician_astar_and_alternatives():
    scout_env = ScoutAgent().analyze(
        enemy_base={
            "town_hall_level": 12,
            "known_defenses": [{"type": "Eagle Artillery", "x": 0.5, "y": 0.5}],
        }
    )
    tac_env = BattleTacticianAgent().plan(
        scout_output=scout_env.output,
        player={
            "town_hall_level": 12,
            "army_levels": {"troops": {"Hog Rider": 9, "Miner": 6, "Wizard": 8, "Baby Dragon": 6}},
            "preferences": {"preferred_attack_styles": ["hybrid"]},
        },
    )
    _assert_envelope_and_explanation(tac_env)
    assert tac_env.output["attack_route"]["method"] == "networkx_astar_grid_approximation"
    assert tac_env.output["attack_route"]["is_exact_troop_simulator"] is False
    assert len(tac_env.output["deployment_steps"]) >= 4
    assert len(tac_env.output["alternative_strategies"]) >= 2


def test_critic_agent_blocks_hard_violations():
    scout_env = ScoutAgent().analyze(enemy_base={"town_hall_level": 12})
    critic_env = CriticVerificationAgent().review(
        scout_output=scout_env.output,
        strategist_output={
            "name": "Hybrid (Hog-Miner)",
            "attack_style": "hybrid",
            "troop_composition": {"Hog Rider": 50},  # 250 > TH7 200 cap
            "spells": {"Heal": 5},                   # 10 > TH7 6 cap
            "steps": [],
        },
        player={"town_hall_level": 7},
    )
    _assert_envelope_and_explanation(critic_env)
    assert critic_env.output["approved"] is False
    assert critic_env.output["needs_revision"] is True
    assert len(critic_env.output["violated_constraints"]) >= 2


def test_upgrade_economy_agent_mcda_dag_and_feasibility():
    env = UpgradeEconomyAgent().recommend_and_schedule(
        town_hall_level=12,
        builders_total=3,
        builders_available=2,
        resources={"gold": 5_000_000, "elixir": 6_000_000, "dark_elixir": 150_000},
        goals=["war"],
        items=[
            {"kind": "building", "name": "Laboratory", "level": 9, "max_level": 10, "is_upgrading": False},
            {"kind": "troop", "name": "Hog Rider", "level": 8, "max_level": 9, "is_upgrading": False},
            {"kind": "hero", "name": "Archer Queen", "level": 55, "max_level": 65, "is_upgrading": False},
            {"kind": "building", "name": "Cannon", "level": 15, "max_level": 15, "is_upgrading": False},  # maxed -> skipped
        ],
    )
    _assert_envelope_and_explanation(env)
    recs = env.output["recommendations"]
    names = [r["target_name"] for r in recs]
    assert "Cannon" not in names
    assert names.index("Laboratory") < names.index("Hog Rider")  # DAG dependency ordering
    assert all("approximate" in r["estimate_warning"].lower() for r in recs)
    assert len(env.output["schedule"]) == len(recs)


def test_statistical_and_adaptive_agent_cold_start_and_linucb():
    stats = StatisticalEngine()
    empty = stats.summarize_history([])
    assert empty["total_attacks"] == 0 and empty["sufficient_data"] is False

    # Cold start (< 3 battles)
    agent = AdaptiveIntelligenceAgent(stats)
    cold_env = agent.analyze_and_recommend(
        player_th=12, army_levels={}, preferred_styles=["hybrid"],
        preferred_troops=[], learned_weights={}, history_rows=[],
    )
    _assert_envelope_and_explanation(cold_env)
    assert "cold_start" in cold_env.output["adaptation_status"]

    # Reward function & LinUCB update with >= 3 battles
    assert compute_attack_reward(stars=3, destruction_percentage=100.0) == 1.0
    assert compute_attack_reward(stars=0, destruction_percentage=0.0) == 0.0

    bandit = ContextualLinUCBBandit()
    arm_state = bandit.update_arm(context=[1.0, 0.7, 0.5, 0.8, 1.0, 0.5], reward=1.0)
    history = [
        {"battle_id": i, "result": "win", "stars": 3, "destruction_percentage": 96.0,
         "strategy_name": "Hybrid (Hog-Miner)", "troop_composition": {"Hog Rider": 12}, "mistakes": []}
        for i in range(1, 5)
    ]
    warm_env = agent.analyze_and_recommend(
        player_th=12, army_levels={}, preferred_styles=["hybrid"],
        preferred_troops=[], learned_weights={}, history_rows=history,
        arm_states={"Hybrid (Hog-Miner)": arm_state},
    )
    assert "contextual_linucb_active" in warm_env.output["adaptation_status"]
    assert warm_env.output["behaviour_summary"]["mean_stars"] == 3.0
    assert warm_env.output["behaviour_summary"]["ema_destruction"] == 96.0


def test_game_knowledge_provenance():
    gk = GameKnowledgeEngine()
    d = gk.get_defense("Eagle Artillery")
    assert d["reliability_status"] == "approximate_estimate"
    assert d["data_version"] == gk.version
    assert gk.get_troop("Hog Rider")["reliability_status"] == "community_sourced"
