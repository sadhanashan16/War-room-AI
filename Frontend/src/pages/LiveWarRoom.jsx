import React, { useEffect } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  Play,
  Pause,
  Square,
  RefreshCw,
  CheckCircle2,
  XOctagon,
  AlertTriangle,
  Cpu,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { WAR_ROOM_AGENTS } from "../data/mockAgents";
import { ATTACK_STEPS } from "../data/mockStrategies";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

const SIM_MESSAGES = [
  { source: "Scout Agent", level: "info", msg: "Verified western wall gap for Super Wall Breaker pathing (Demo)." },
  { source: "Critic Agent", level: "warning", msg: "Reminder: hold 2x Freeze Spells for Eastern Scattershot & Royal Champion." },
  { source: "Economy Agent", level: "info", msg: "Confirmed Clan Castle Battle Blimp fill: 2x Dragon, 2x Balloon." },
  { source: "Chief Reviewer", level: "success", msg: "Strategy health check green — 84% demo 3-star confidence steady." },
];

export default function LiveWarRoom() {
  const {
    warRoomStatus,
    setWarRoomStatus,
    liveEvents,
    addLiveEvent,
    strategyApproved,
    setStrategyApproved,
    currentAttackStep,
    activeStrategy,
    addToast,
    backendStatus,
    wsStatus,
    busyAction,
    liveStrategy,
    runRealWarRoom,
    approveRealStrategy,
  } = useApp();

  useEffect(() => {
    if (backendStatus === "online" || warRoomStatus !== "Running") return;
    const interval = setInterval(() => {
      const sample = SIM_MESSAGES[Math.floor(Math.random() * SIM_MESSAGES.length)];
      addLiveEvent(sample.source, sample.level, sample.msg);
    }, 5500);
    return () => clearInterval(interval);
  }, [backendStatus, warRoomStatus, addLiveEvent]);

  const currentStage = (liveStrategy?.steps?.length ? liveStrategy.steps[currentAttackStep] : null) || ATTACK_STEPS[currentAttackStep] || ATTACK_STEPS[0];

  const handleControl = async (nextStatus, msg) => {
    if (backendStatus === "online" && nextStatus === "Running") {
      await runRealWarRoom();
      return;
    }
    setWarRoomStatus(nextStatus);
    addLiveEvent("Chief Aryan", "info", msg);
    addToast(`War Room ${nextStatus}`, msg, nextStatus === "Stopped" ? "red" : "sky");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "AI War Room" },
          { label: "Live War Room Control" },
        ]}
        title="Live War Room Control Dashboard"
        subtitle="Operational control panel for monitoring simulated agent health, active session state, approvals, and event logs."
        badge={{
          label: backendStatus === "online" ? `Live Backend • WS ${wsStatus}` : "Simulated Demo Telemetry",
          tone: backendStatus === "online" && wsStatus === "connected" ? "green" : "elixir",
        }}
        actions={
          <>
            {warRoomStatus !== "Running" ? (
              <GameButton
                variant="green"
                onClick={() => handleControl("Running", "Started / resumed simulated War Room session.")}
              >
                <Play className="w-4 h-4" /> {warRoomStatus === "Paused" ? "Resume" : "Start Session"}
              </GameButton>
            ) : (
              <GameButton
                variant="gold"
                onClick={() => handleControl("Paused", "Paused simulated War Room session.")}
              >
                <Pause className="w-4 h-4" /> Pause Session
              </GameButton>
            )}
            <GameButton
              variant="red"
              onClick={() => handleControl("Stopped", "Stopped simulated War Room session.")}
            >
              <Square className="w-4 h-4" /> Stop
            </GameButton>
          </>
        }
      />

      {/* Operational Status Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <GamePanel variant="wood">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Current Session</p>
          <p className="font-display text-xl text-white mt-1">Target #3 • Crimson Citadel</p>
          <GameBadge tone={warRoomStatus === "Running" ? "green" : warRoomStatus === "Paused" ? "gold" : "red"} className="mt-2">
            {warRoomStatus} (Demo)
          </GameBadge>
        </GamePanel>

        <GamePanel variant="wood">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Strategy Status</p>
          <p className="font-display text-xl text-white mt-1 truncate">{activeStrategy.name}</p>
          <GameBadge tone={strategyApproved ? "green" : "gold"} className="mt-2">
            {strategyApproved ? "Approved" : "Pending Human Approval"}
          </GameBadge>
        </GamePanel>

        <GamePanel variant="wood">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Current Attack Phase</p>
          <p className="font-display text-xl text-[#9BE2FF] mt-1">
            Step {currentStage.step}: {currentStage.phase}
          </p>
          <Link to="/battle/progress" className="text-xs font-extrabold text-[#FFD97D] hover:underline mt-2 inline-block">
            Adjust Progress →
          </Link>
        </GamePanel>

        <GamePanel variant="wood">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Pending Approvals</p>
          <p className="font-display text-2xl text-white mt-1">{strategyApproved ? 0 : 1} Action</p>
          <p className="text-xs font-bold text-[#E6CFAF] mt-1">
            {strategyApproved ? "All strategies signed off" : "Final Blueprint sign-off"}
          </p>
        </GamePanel>
      </div>

      {/* Agent Health + Controls + Event Stream */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-5 space-y-4">
          <GamePanel variant="forest" className="space-y-3">
            <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
              <Cpu className="w-5 h-5" /> Agent Health & Status (Demo)
            </h2>
            <div className="space-y-2">
              {WAR_ROOM_AGENTS.map((ag) => (
                <div key={ag.id} className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <span
                      className={`w-2.5 h-2.5 rounded-full ${
                        warRoomStatus === "Running" ? "bg-[#9FE062] animate-pulse" : "bg-[#F5BD45]"
                      }`}
                    />
                    <div>
                      <p className="text-xs font-extrabold text-[#FFF9E8]">{ag.name}</p>
                      <p className="text-[10px] font-bold text-[#CBE4B6]">{ag.role}</p>
                    </div>
                  </div>
                  <GameBadge tone={warRoomStatus === "Stopped" ? "red" : "green"}>
                    {warRoomStatus === "Stopped" ? "Offline" : "Healthy"}
                  </GameBadge>
                </div>
              ))}
            </div>
          </GamePanel>

          <GamePanel variant="parchment" className="space-y-3">
            <h2 className="font-display text-lg text-[#352012]">Command Overrides & Approvals</h2>
            <div className="flex flex-wrap gap-2">
              <GameButton
                variant="green"
                size="sm"
                onClick={() => {
                  setStrategyApproved(true);
                  addLiveEvent("Chief Aryan", "approval", "Approved active AI recommendation in Live Control.");
                  addToast("Recommendation Approved", "Blueprint marked as Chief Approved.", "green");
                }}
              >
                <CheckCircle2 className="w-3.5 h-3.5" /> Approve Recommendation
              </GameButton>
              <GameButton
                variant="stone"
                size="sm"
                onClick={() => {
                  addLiveEvent("Chief Aryan", "warning", "Requested Critic Agent re-evaluation of spell timing.");
                  addToast("Review Requested", "Critic Agent queued a simulated re-check.", "sky");
                }}
              >
                <RefreshCw className="w-3.5 h-3.5" /> Request Strategy Review
              </GameButton>
              <GameButton
                variant="red"
                size="sm"
                onClick={() => {
                  setStrategyApproved(false);
                  addLiveEvent("Chief Aryan", "warning", "Overrode AI pick for manual army adjustment.");
                  addToast("Recommendation Overridden", "Manual strategy mode enabled.", "red");
                }}
              >
                <XOctagon className="w-3.5 h-3.5" /> Override Recommendation
              </GameButton>
            </div>
            <div className="p-2.5 rounded-xl bg-[#D84B42]/15 border border-[#D84B42]/50 flex items-start gap-2 text-xs font-extrabold text-[#8E1C16]">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>Important Warning: Suspected Tornado Trap adjacent to Town Hall 15; keep Warden Tome ready.</span>
            </div>
          </GamePanel>
        </div>

        {/* Chronological Event Stream */}
        <GamePanel variant="forest" className="xl:col-span-7 space-y-3">
          <div className="flex items-center justify-between border-b border-[#497A4A] pb-2">
            <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
              <Activity className="w-5 h-5" /> Simulated Live Event Stream
            </h2>
            <GameBadge tone="sky">{liveEvents.length} Events</GameBadge>
          </div>
          <div className="space-y-2 max-h-[460px] overflow-y-auto pr-1">
            {liveEvents.map((ev) => (
              <div
                key={ev.id}
                className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-start justify-between gap-3"
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] font-black text-[#FFD97D]">{ev.source}</span>
                    <GameBadge
                      tone={
                        ev.level === "warning"
                          ? "red"
                          : ev.level === "success" || ev.level === "approval"
                          ? "green"
                          : "sky"
                      }
                    >
                      {ev.level}
                    </GameBadge>
                  </div>
                  <p className="text-xs font-semibold text-[#E8F4DD] mt-1">{ev.message}</p>
                </div>
                <span className="text-[10px] font-bold text-[#9BE2FF] shrink-0">{ev.time}</span>
              </div>
            ))}
          </div>
        </GamePanel>
      </div>
    </div>
  );
}
