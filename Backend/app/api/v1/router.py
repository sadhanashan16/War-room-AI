from fastapi import APIRouter

from app.api.v1.endpoints import (
    agents,
    analysis,
    attack_steps,
    auth,
    automation,
    bases,
    battles,
    behavior,
    blueprints,
    companion,
    dashboard,
    explanations,
    game_data,
    history,
    memory,
    performance,
    players,
    progress,
    recommendations,
    strategies,
    upgrades,
    users,
    village,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(players.router, prefix="/players", tags=["players"])
api_router.include_router(game_data.router, prefix="/game-data", tags=["game-data"])
api_router.include_router(bases.router, prefix="/bases", tags=["bases"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(strategies.router, prefix="/strategies", tags=["strategies"])
api_router.include_router(explanations.router, prefix="/explanations", tags=["explanations"])
api_router.include_router(blueprints.router, prefix="/blueprints", tags=["blueprints"])
api_router.include_router(companion.router, prefix="/companion", tags=["companion"])
api_router.include_router(attack_steps.router, prefix="/attack-steps", tags=["attack-steps"])
api_router.include_router(battles.router, prefix="/battles", tags=["battles"])
api_router.include_router(progress.router, prefix="/progress", tags=["progress"])
api_router.include_router(performance.router, prefix="/performance", tags=["performance"])
api_router.include_router(behavior.router, prefix="/behavior", tags=["behavior"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(village.router, prefix="/village", tags=["village"])
api_router.include_router(upgrades.router, prefix="/upgrades", tags=["upgrades"])
api_router.include_router(history.router, prefix="/history", tags=["history"])
api_router.include_router(memory.router, prefix="/memory", tags=["memory"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(automation.router, prefix="/automation", tags=["automation"])
