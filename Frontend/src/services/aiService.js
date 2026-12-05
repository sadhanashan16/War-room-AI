/**
 * AI service layer: connects to real WARROOM AI Backend endpoints when online,
 * with explicit demo fallbacks clearly flagged as `isDemoOutput: true`.
 */

import { DETECTED_STRUCTURES, OVERLAY_MARKERS } from "../data/mockBaseAnalysis";
import { STRATEGIES } from "../data/mockStrategies";
import { warroomApi } from "./apiClient";

export async function analyzeEnemyBaseLive({ name = "Target Base", townHallLevel = 15, imageFile = null, knownDefenses = [] } = {}) {
  const base = await warroomApi.createBase({
    name,
    town_hall_level: townHallLevel,
    known_defenses: knownDefenses,
  });
  if (imageFile) {
    await warroomApi.uploadBaseImage(base.id, imageFile);
  }
  const analysis = await warroomApi.runAnalysis(base.id, imageFile ? "ocr_map" : null);
  return { base, analysis, isDemoOutput: Boolean(analysis.is_mock) };
}

export async function runWarRoomLive({ enemyBaseId, analysisId = null, userNotes = null } = {}) {
  return warroomApi.runWarRoom({
    enemy_base_id: enemyBaseId,
    analysis_id: analysisId,
    user_notes: userNotes,
  });
}

export async function analyzeEnemyBaseDemo(imageMeta) {
  await new Promise((r) => setTimeout(r, 500));
  return {
    status: "completed",
    isDemoOutput: true,
    scannedAt: new Date().toLocaleTimeString(),
    imageName: imageMeta?.name || "crimson-citadel-th15.svg",
    structures: DETECTED_STRUCTURES,
    overlays: OVERLAY_MARKERS,
  };
}

export function generatePersonalizedStrategyDemo({ preferredStyle, troopLevels, heroLevels, selectedId }) {
  const base = STRATEGIES.find((s) => s.id === selectedId) || STRATEGIES[0];
  return {
    ...base,
    isDemoOutput: true,
    tunedForStyle: preferredStyle,
    queenLevel: heroLevels?.aq ?? 89,
    dragonLevel: troopLevels?.dragon ?? 10,
  };
}
