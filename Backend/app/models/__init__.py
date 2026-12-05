"""Import all models so SQLAlchemy metadata (and Alembic) sees every table."""
from app.models.automation import AutomationExecution, AutomationJob
from app.models.base import BaseAnalysis, EnemyBase, IdentifiedStructure
from app.models.battle import AttackHistory, Battle, BattleEvent, BattleProgress, Notification
from app.models.intelligence import (
    PlayerBehaviorProfile,
    PlayerMemory,
    PlayerPerformance,
    RecommendationFeedback,
    RecommendationHistory,
    RLExperience,
)
from app.models.strategy import (
    AgentExecution,
    AgentMessage,
    AttackBlueprint,
    AttackStep,
    AttackStrategy,
    BlueprintAnnotation,
    StrategyAlternative,
    StrategyExplanation,
)
from app.models.user import PlayerPreference, PlayerProfile, User
from app.models.village import (
    Building,
    Hero,
    Spell,
    Troop,
    UpgradeRecommendation,
    UpgradeSchedule,
    VillageProfile,
)

__all__ = [
    "AgentExecution", "AgentMessage", "AttackBlueprint", "AttackHistory", "AttackStep", "AttackStrategy",
    "AutomationExecution", "AutomationJob",
    "BaseAnalysis", "Battle", "BattleEvent", "BattleProgress", "BlueprintAnnotation", "Building",
    "EnemyBase", "Hero", "IdentifiedStructure", "Notification", "PlayerBehaviorProfile", "PlayerMemory",
    "PlayerPerformance", "PlayerPreference", "PlayerProfile", "RLExperience", "RecommendationFeedback",
    "RecommendationHistory", "Spell", "StrategyAlternative", "StrategyExplanation", "Troop",
    "UpgradeRecommendation", "UpgradeSchedule", "User", "VillageProfile",
]
