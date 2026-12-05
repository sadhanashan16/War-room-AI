import React, { createContext, useContext, useState, useEffect, useCallback, useRef } from "react";
import { PLAYER_PROFILE, INITIAL_NOTIFICATIONS } from "../data/mockVillage";
import { TROOPS, SPELLS, HEROES } from "../data/mockTroops";
import { STRATEGIES, ATTACK_STEPS } from "../data/mockStrategies";
import { INITIAL_LIVE_EVENTS } from "../data/mockAgents";
import { UPGRADE_PRIORITIES, INITIAL_SCHEDULE_TASKS } from "../data/mockUpgrades";
import {
  fetchCurrentUser,
  getToken,
  login as apiLogin,
  register as apiRegister,
  setToken,
  warroomApi,
} from "../services/apiClient";
import { WarRoomWSClient } from "../services/wsClient";
import { analyzeEnemyBaseLive, runWarRoomLive } from "../services/aiService";

const STORAGE_KEY = "warroom_ai_state_v1";

const defaultTroopMap = Object.fromEntries(TROOPS.map((t) => [t.id, t.level]));
const defaultSpellMap = Object.fromEntries(SPELLS.map((s) => [s.id, s.level]));
const defaultHeroMap = Object.fromEntries(HEROES.map((h) => [h.id, h.level]));

const AppContext = createContext(null);

function loadPersisted() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function AppProvider({ children }) {
  const saved = loadPersisted();

  const [player, setPlayer] = useState(saved.player || PLAYER_PROFILE);
  const [notifications, setNotifications] = useState(INITIAL_NOTIFICATIONS);
  const [toasts, setToasts] = useState([]);

  // Auth & Backend & WebSocket live state
  const [authUser, setAuthUser] = useState(null);
  const [authChecked, setAuthChecked] = useState(false);
  const [backendStatus, setBackendStatus] = useState("connecting"); // connecting | online | offline
  const [backendError, setBackendError] = useState(null);
  const [wsStatus, setWsStatus] = useState("disconnected"); // disconnected | connecting | connected
  const [liveDashboard, setLiveDashboard] = useState(null);
  const [liveBase, setLiveBase] = useState(null);
  const [liveAnalysis, setLiveAnalysis] = useState(null);
  const [liveExecution, setLiveExecution] = useState(null);
  const [liveStrategy, setLiveStrategy] = useState(null);
  const [liveBlueprint, setLiveBlueprint] = useState(null);
  const [liveExplanations, setLiveExplanations] = useState([]);
  const [liveBattle, setLiveBattle] = useState(null);
  const [liveHistory, setLiveHistory] = useState([]);
  const [livePerformance, setLivePerformance] = useState(null);
  const [liveBehavior, setLiveBehavior] = useState(null);
  const [liveRecommendations, setLiveRecommendations] = useState([]);
  const [liveVillage, setLiveVillage] = useState(null);
  const [liveSchedule, setLiveSchedule] = useState([]);
  const [busyAction, setBusyAction] = useState(false);

  // Enemy Base state
  const [uploadedBaseImage, setUploadedBaseImage] = useState(saved.uploadedBaseImage || null);
  const [uploadedBaseName, setUploadedBaseName] = useState(saved.uploadedBaseName || "Crimson Citadel (Demo TH15 Base)");
  const [baseAnalysisDone, setBaseAnalysisDone] = useState(saved.baseAnalysisDone ?? true);

  // Strategy & Personalization state
  const [selectedStrategyId, setSelectedStrategyId] = useState(saved.selectedStrategyId || "hydra-clone");
  const [preferredStyle, setPreferredStyle] = useState(saved.preferredStyle || PLAYER_PROFILE.preferredStyle);
  const [troopLevels, setTroopLevels] = useState(saved.troopLevels || defaultTroopMap);
  const [spellLevels, setSpellLevels] = useState(saved.spellLevels || defaultSpellMap);
  const [heroLevels, setHeroLevels] = useState(saved.heroLevels || defaultHeroMap);
  const [customArmy, setCustomArmy] = useState(saved.customArmy || STRATEGIES[0].army);
  const [strategyApproved, setStrategyApproved] = useState(saved.strategyApproved ?? false);

  // Battle Companion Popup state
  const [companionOpen, setCompanionOpen] = useState(saved.companionOpen ?? false);
  const [companionMinimized, setCompanionMinimized] = useState(false);
  const [companionPaused, setCompanionPaused] = useState(false);
  const [currentAttackStep, setCurrentAttackStep] = useState(saved.currentAttackStep ?? 0);
  const [completedAttackSteps, setCompletedAttackSteps] = useState(saved.completedAttackSteps || []);

  // Live War Room state
  const [warRoomStatus, setWarRoomStatus] = useState("Idle");
  const [liveEvents, setLiveEvents] = useState(INITIAL_LIVE_EVENTS);

  // Upgrades state
  const [upgradePriorities, setUpgradePriorities] = useState(saved.upgradePriorities || UPGRADE_PRIORITIES);
  const [scheduleTasks, setScheduleTasks] = useState(saved.scheduleTasks || INITIAL_SCHEDULE_TASKS);

  // Settings state
  const [settings, setSettings] = useState(
    saved.settings || {
      animations: true,
      autoOpenCompanion: true,
      soundBadges: true,
      demoWatermarks: true,
    }
  );

  const wsRef = useRef(null);

  useEffect(() => {
    try {
      const payload = {
        player,
        uploadedBaseImage,
        uploadedBaseName,
        baseAnalysisDone,
        selectedStrategyId,
        preferredStyle,
        troopLevels,
        spellLevels,
        heroLevels,
        customArmy,
        strategyApproved,
        companionOpen,
        currentAttackStep,
        completedAttackSteps,
        upgradePriorities,
        scheduleTasks,
        settings,
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
    } catch {
      // ignore quota errors
    }
  }, [
    player, uploadedBaseImage, uploadedBaseName, baseAnalysisDone,
    selectedStrategyId, preferredStyle, troopLevels, spellLevels, heroLevels,
    customArmy, strategyApproved, companionOpen, currentAttackStep,
    completedAttackSteps, upgradePriorities, scheduleTasks, settings,
  ]);

  const addToast = useCallback((title, message, tone = "gold") => {
    const id = `toast-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    setToasts((prev) => [...prev.slice(-3), { id, title, message, tone }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 3800);
  }, []);

  const dismissToast = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  const addLiveEvent = useCallback((source, level, message) => {
    const now = new Date();
    const time = now.toTimeString().slice(0, 8);
    setLiveEvents((prev) => [{ id: `ev-${Date.now()}-${Math.random().toString(36).slice(2, 5)}`, time, source, level, message }, ...prev.slice(0, 39)]);
  }, []);

  const refreshBackendData = useCallback(async () => {
    try {
      await warroomApi.health();
      const token = getToken();
      if (!token) {
        setAuthUser(null);
        setAuthChecked(true);
        setBackendStatus("online");
        return false;
      }
      let me;
      try {
        me = await fetchCurrentUser();
        setAuthUser(me);
        setAuthChecked(true);
      } catch {
        setToken("");
        setAuthUser(null);
        setAuthChecked(true);
        setBackendStatus("online");
        return false;
      }

      // Ensure player profile exists for new user
      try {
        await warroomApi.getPlayer();
      } catch {
        await warroomApi.createPlayer({
          player_name: PLAYER_PROFILE.name,
          town_hall_level: PLAYER_PROFILE.townHall || 15,
          trophies: PLAYER_PROFILE.trophies || 5200,
          war_stars: PLAYER_PROFILE.warStars || 1400,
          army_levels: {
            troops: { "Hog Rider": 11, Miner: 8, Balloon: 10, "Lava Hound": 6, Pekka: 9, Wizard: 10, Dragon: 10 },
            spells: { Rage: 6, Heal: 8, Freeze: 7, Haste: 5 },
            heroes: { "Barbarian King": 85, "Archer Queen": 89, "Grand Warden": 64 },
          },
          goals: ["war"],
        });
        await warroomApi.setPreferences({
          preferred_attack_styles: ["air", "hybrid"],
          preferred_troops: ["Hog Rider", "Balloon"],
          risk_tolerance: "medium",
        });
      }

      // Ensure village profile exists
      try {
        await warroomApi.getVillage();
      } catch {
        await warroomApi.upsertVillage({
          town_hall_level: PLAYER_PROFILE.townHall || 15,
          builders_total: 6,
          builders_available: 3,
          gold: 12000000,
          elixir: 11500000,
          dark_elixir: 240000,
          goals: ["war"],
          buildings: [
            { name: "Laboratory", level: 12, max_level: 14, category: "army" },
            { name: "Eagle Artillery", level: 5, max_level: 6, category: "defense" },
            { name: "Inferno Tower", level: 8, max_level: 9, category: "defense" },
            { name: "Air Defense", level: 12, max_level: 13, category: "defense" },
          ],
          heroes: [
            { name: "Archer Queen", level: 89, max_level: 95 },
            { name: "Grand Warden", level: 64, max_level: 70 },
          ],
          troops: [{ name: "Hog Rider", level: 11, max_level: 12 }],
          spells: [{ name: "Rage", level: 6, max_level: 6 }],
        });
        await warroomApi.generateUpgrades(8);
        await warroomApi.planSchedule(6);
      }

      const [dash, hist, beh, recs, sched, bps] = await Promise.all([
        warroomApi.dashboard(),
        warroomApi.listHistory().catch(() => []),
        warroomApi.getBehavior().catch(() => null),
        warroomApi.listRecommendations().catch(() => []),
        warroomApi.listSchedule().catch(() => []),
        warroomApi.listBlueprints().catch(() => []),
      ]);

      setLiveDashboard(dash);
      if (dash.player_profile) {
        setPlayer((prev) => ({
          ...prev,
          name: dash.player_profile.player_name || prev.name,
          townHall: dash.player_profile.town_hall_level || prev.townHall,
          trophies: dash.player_profile.trophies ?? prev.trophies,
          warStars: dash.player_profile.war_stars ?? prev.warStars,
        }));
      }
      if (dash.latest_base_analysis) setLiveAnalysis(dash.latest_base_analysis);
      if (dash.agent_execution) setLiveExecution(dash.agent_execution);
      if (dash.current_strategy) {
        setLiveStrategy(dash.current_strategy);
        setLiveExplanations(dash.current_strategy.explanations || []);
        setStrategyApproved(dash.current_strategy.status === "selected");
      }
      if (dash.current_battle) setLiveBattle(dash.current_battle);
      if (Array.isArray(bps) && bps.length > 0) setLiveBlueprint(bps[0]);
      if (dash.notifications?.length) {
        setNotifications(
          dash.notifications.map((n) => ({
            id: n.id,
            title: n.title,
            message: n.message,
            category: n.category,
            priority: n.priority,
            read: n.is_read,
            time: new Date(n.created_at).toLocaleTimeString(),
          }))
        );
      }
      if (dash.performance_summary) setLivePerformance(dash.performance_summary);
      if (dash.village_progression) setLiveVillage(dash.village_progression);
      if (dash.pending_upgrade_recommendations?.length) {
        const tierForRank = (rank) => (rank <= 2 ? "Critical" : rank <= 4 ? "High" : rank <= 6 ? "Medium" : "Low");
        setUpgradePriorities(
          dash.pending_upgrade_recommendations.map((u) => ({
            id: u.id,
            name: u.target_name,
            type: u.target_type,
            currentLevel: u.current_level,
            targetLevel: u.target_level,
            priority: tierForRank(u.priority),
            priorityRank: u.priority,
            score: u.priority_score,
            resourceType: u.resource_type,
            cost: u.resource_cost,
            durationHours: u.duration_hours,
            reason: u.reason,
            estimateNote: u.estimate_note,
            approved: u.status === "scheduled",
          }))
        );
      }
      setLiveHistory(Array.isArray(hist) ? hist : []);
      setLiveBehavior(beh);
      setLiveRecommendations(Array.isArray(recs) ? recs : []);
      setLiveSchedule(Array.isArray(sched) ? sched : []);
      if (Array.isArray(sched) && sched.length) {
        setScheduleTasks(
          sched.map((s, idx) => {
            const diffDays = Math.max(1, Math.round((new Date(s.end_at) - new Date(s.start_at)) / 86400000));
            return {
              id: s.id,
              name: `${s.target_name} (${s.target_type})`,
              slot: s.builder_slot === 0 ? "Laboratory" : `Builder #${s.builder_slot}`,
              category: s.target_type,
              dayStart: idx + 1,
              durationDays: diffDays,
              cost: s.resource_cost,
              resource: s.resource_type,
              priority: idx < 2 ? "Critical" : "High",
              warConflict: (s.conflicts || []).length > 0,
              conflicts: s.conflicts || [],
            };
          })
        );
      }

      setBackendStatus("online");
      setBackendError(null);
      return true;
    } catch (err) {
      setAuthChecked(true);
      setBackendStatus("offline");
      setBackendError(err?.message || "Backend unreachable");
      return false;
    }
  }, []);

  // Hydrate backend data on mount
  useEffect(() => {
    refreshBackendData();
  }, [refreshBackendData]);

  // Attach WebSocket whenever authenticated & backend is online
  useEffect(() => {
    if (!authUser || backendStatus !== "online") return undefined;
    let mounted = true;
    const ws = new WarRoomWSClient({
      onStatusChange: (st) => mounted && setWsStatus(st),
      onEvent: (msg) => {
        if (!mounted) return;
        const ev = msg.event;
        const d = msg.data || {};
        addLiveEvent(d.agent || "warroom", ev.includes("objection") ? "warn" : "info", `${ev}: ${JSON.stringify(d).slice(0, 120)}`);
        if (ev === "final_recommendation_generated") {
          setWarRoomStatus("Idle");
          refreshBackendData();
        } else if (ev.startsWith("automation_")) {
          addToast(d.title || "Automation Update", d.message || ev, "sky");
          refreshBackendData();
        }
      },
    });
    ws.connect();
    wsRef.current = ws;
    return () => {
      mounted = false;
      ws.disconnect();
    };
  }, [authUser, backendStatus, refreshBackendData, addLiveEvent, addToast]);

  // Live Backend Actions
  const runRealBaseAnalysis = useCallback(
    async ({ name = "Enemy War Base", townHallLevel = 15, imageFile = null, knownDefenses = [] } = {}) => {
      setBusyAction(true);
      try {
        const { base, analysis } = await analyzeEnemyBaseLive({ name, townHallLevel, imageFile, knownDefenses });
        setLiveBase(base);
        setLiveAnalysis(analysis);
        setBaseAnalysisDone(true);
        addToast("Scout Analysis Complete", analysis.summary || `Analyzed TH${townHallLevel} base.`, "green");
        await refreshBackendData();
        return { base, analysis };
      } catch (err) {
        addToast("Base Analysis Failed", err.message, "red");
        throw err;
      } finally {
        setBusyAction(false);
      }
    },
    [addToast, refreshBackendData]
  );

  const runRealWarRoom = useCallback(
    async ({ enemyBaseId = null, analysisId = null, userNotes = null } = {}) => {
      setBusyAction(true);
      setWarRoomStatus("Running");
      try {
        let baseId = enemyBaseId || liveBase?.id || liveAnalysis?.enemy_base_id;
        let aId = analysisId || liveAnalysis?.id;
        if (!baseId) {
          const created = await runRealBaseAnalysis({ name: uploadedBaseName, townHallLevel: player.townHall || 15 });
          baseId = created.base.id;
          aId = created.analysis.id;
        }
        const res = await runWarRoomLive({ enemyBaseId: baseId, analysisId: aId, userNotes });
        setLiveExecution(res.execution);
        setLiveStrategy(res.strategy);
        setLiveExplanations(res.strategy.explanations || []);
        setStrategyApproved(res.strategy.status === "selected");
        const bp = await warroomApi.createBlueprint(res.strategy.id).catch(() => null);
        if (bp) setLiveBlueprint(bp);
        addToast("War Room Complete", `Recommended: ${res.strategy.name}`, "gold");
        await refreshBackendData();
        return res;
      } catch (err) {
        addToast("War Room Error", err.message, "red");
        throw err;
      } finally {
        setWarRoomStatus("Idle");
        setBusyAction(false);
      }
    },
    [liveBase, liveAnalysis, uploadedBaseName, player.townHall, runRealBaseAnalysis, addToast, refreshBackendData]
  );

  const approveRealStrategy = useCallback(
    async (strategyId = null) => {
      const id = strategyId || liveStrategy?.id;
      if (!id) {
        setStrategyApproved(true);
        return null;
      }
      setBusyAction(true);
      try {
        const updated = await warroomApi.selectStrategy(id);
        setLiveStrategy(updated);
        setStrategyApproved(true);
        const battle = await warroomApi.createBattle({
          strategy_id: updated.id,
          enemy_base_id: updated.enemy_base_id,
          start_immediately: true,
        });
        setLiveBattle(battle);
        addToast("Strategy Approved", `${updated.name} locked in and Battle #${battle.id} started.`, "green");
        await refreshBackendData();
        return { strategy: updated, battle };
      } catch (err) {
        addToast("Approval Failed", err.message, "red");
        throw err;
      } finally {
        setBusyAction(false);
      }
    },
    [liveStrategy, addToast, refreshBackendData]
  );

  const selectStrategy = useCallback(
    (id) => {
      const found = STRATEGIES.find((s) => s.id === id);
      if (!found) return;
      setSelectedStrategyId(id);
      setCustomArmy(found.army);
      addToast("Strategy Selected", `${found.name} loaded into Blueprint & Companion.`, "green");
      addLiveEvent("Chief Aryan", "info", `Switched active strategy to ${found.name}.`);
    },
    [addToast, addLiveEvent]
  );

  const toggleAttackStepComplete = useCallback(
    async (stepNum) => {
      setCompletedAttackSteps((prev) => {
        const exists = prev.includes(stepNum);
        const next = exists ? prev.filter((s) => s !== stepNum) : [...prev, stepNum];
        if (!exists && stepNum - 1 === currentAttackStep && currentAttackStep < ATTACK_STEPS.length - 1) {
          setCurrentAttackStep(currentAttackStep + 1);
        }
        return next;
      });
      if (liveBattle?.id) {
        try {
          const updated = await warroomApi.completeStep(liveBattle.id, stepNum, "completed");
          setLiveBattle(updated);
        } catch {
          // keep local step state if offline
        }
      }
    },
    [currentAttackStep, liveBattle]
  );

  const resetAttackProgress = useCallback(() => {
    setCompletedAttackSteps([]);
    setCurrentAttackStep(0);
    addToast("Attack Progress Reset", "All attack phases cleared for a fresh run.", "sky");
  }, [addToast]);

  const resetDemoStorage = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    window.location.reload();
  }, []);

  const unreadCount = notifications.filter((n) => !n.read).length;

  const markAllNotificationsRead = useCallback(async () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
    if (backendStatus === "online") {
      await warroomApi.markAllRead().catch(() => {});
    }
  }, [backendStatus]);

  const loginWithCredentials = useCallback(
    async ({ identifier, password, remember = true }) => {
      const res = await apiLogin(identifier.trim(), password, remember);
      setAuthUser(res.user);
      setAuthChecked(true);
      await refreshBackendData();
      return res;
    },
    [refreshBackendData]
  );

  const registerAccount = useCallback(
    async ({ email, username, password, fullName, remember = true }) => {
      const res = await apiRegister(email.trim(), username.trim(), password, fullName?.trim() || "War Room Chief", remember);
      setAuthUser(res.user);
      setAuthChecked(true);
      await refreshBackendData();
      return res;
    },
    [refreshBackendData]
  );

  const logout = useCallback(() => {
    setToken("");
    setAuthUser(null);
    setAuthChecked(true);
    wsRef.current?.disconnect();
    setWsStatus("disconnected");
    setLiveDashboard(null);
    setLiveBase(null);
    setLiveAnalysis(null);
    setLiveExecution(null);
    setLiveStrategy(null);
    setLiveBlueprint(null);
    setLiveExplanations([]);
    setLiveBattle(null);
    addToast("Signed Out", "Your War Room session has been closed.", "sky");
  }, [addToast]);

  const activeStrategy = STRATEGIES.find((s) => s.id === selectedStrategyId) || STRATEGIES[0];

  return (
    <AppContext.Provider
      value={{
        player, setPlayer,
        authUser, authChecked, isAuthenticated: Boolean(authUser && getToken()),
        loginWithCredentials, registerAccount, logout,
        notifications, unreadCount, markAllNotificationsRead,
        toasts, addToast, dismissToast,
        // Live backend state & actions
        backendStatus, backendError, wsStatus, busyAction,
        liveDashboard, liveBase, liveAnalysis, liveExecution, liveStrategy,
        liveBlueprint, liveExplanations, liveBattle, liveHistory,
        livePerformance, liveBehavior, liveRecommendations, liveVillage, liveSchedule,
        refreshBackendData, runRealBaseAnalysis, runRealWarRoom, approveRealStrategy,
        // Existing compatibility state
        uploadedBaseImage, setUploadedBaseImage,
        uploadedBaseName, setUploadedBaseName,
        baseAnalysisDone, setBaseAnalysisDone,
        selectedStrategyId, activeStrategy, selectStrategy,
        preferredStyle, setPreferredStyle,
        troopLevels, setTroopLevels,
        spellLevels, setSpellLevels,
        heroLevels, setHeroLevels,
        customArmy, setCustomArmy,
        strategyApproved, setStrategyApproved,
        companionOpen, setCompanionOpen,
        companionMinimized, setCompanionMinimized,
        companionPaused, setCompanionPaused,
        currentAttackStep, setCurrentAttackStep,
        completedAttackSteps, toggleAttackStepComplete, resetAttackProgress,
        warRoomStatus, setWarRoomStatus,
        liveEvents, addLiveEvent,
        upgradePriorities, setUpgradePriorities,
        scheduleTasks, setScheduleTasks,
        settings, setSettings,
        resetDemoStorage,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
