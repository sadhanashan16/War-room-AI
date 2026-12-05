import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import {
  Play,
  Pause,
  RotateCcw,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Radar,
  Swords,
  ShieldAlert,
  Hammer,
  Crown,
  ArrowRight,
  MessageSquare,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { WAR_ROOM_AGENTS, AGENT_COMMS_TIMELINE } from "../data/mockAgents";
import { PageHeader, GamePanel, GameButton, GameBadge, ProgressBar } from "../components/game-ui/GameUI";

const AGENT_ICONS = {
  scout: Radar,
  tactician: Swords,
  critic: ShieldAlert,
  economy: Hammer,
  reviewer: Crown,
};

export default function WarRoom() {
  const {
    strategyApproved,
    setStrategyApproved,
    addToast,
    addLiveEvent,
    backendStatus,
    busyAction,
    liveExecution,
    liveStrategy,
    runRealWarRoom,
    approveRealStrategy,
  } = useApp();

  const [simState, setSimState] = useState("Completed"); // Idle | Running | Paused | Completed
  const [activeIndex, setActiveIndex] = useState(WAR_ROOM_AGENTS.length);
  const [expandedIds, setExpandedIds] = useState(["scout", "critic"]);

  useEffect(() => {
    if (backendStatus === "online" || simState !== "Running") return;

    const timer = setTimeout(() => {
      setActiveIndex((prev) => {
        const next = prev + 1;
        if (next >= WAR_ROOM_AGENTS.length) {
          setSimState("Completed");
          addToast("War Room Consensus Reached", "All 5 agents completed simulated analysis.", "green");
          addLiveEvent("Chief Reviewer", "approval", "Multi-Agent simulation completed and queued for approval.");
        }
        return next;
      });
    }, 1100);
    return () => clearTimeout(timer);
  }, [backendStatus, simState, addToast, addLiveEvent]);

  const handleStart = async () => {
    if (backendStatus === "online") {
      setSimState("Running");
      setActiveIndex(0);
      try {
        await runRealWarRoom();
        setActiveIndex(WAR_ROOM_AGENTS.length);
        setSimState("Completed");
      } catch {
        setSimState("Idle");
      }
      return;
    }
    setActiveIndex(0);
    setSimState("Running");
    addToast("War Room Simulation Started", "Agents are collaborating sequentially (Demo).", "sky");
    addLiveEvent("System", "info", "Started Multi-Agent War Room collaboration simulation.");
  };

  const handlePauseResume = () => {
    if (simState === "Running") setSimState("Paused");
    else if (simState === "Paused") setSimState("Running");
  };

  const handleRestart = () => {
    setStrategyApproved(false);
    setActiveIndex(0);
    setSimState("Running");
  };

  const handleApprove = () => {
    setStrategyApproved(true);
    addToast("Final Strategy Approved", "Blueprint & Battle Companion unlocked for execution.", "gold");
    addLiveEvent("Chief Aryan", "success", "Approved Queen Charge Hydra + Blimp Clone strategy.");
  };

  const toggleExpand = (id) => {
    setExpandedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const getStatus = (idx) => {
    if (simState === "Idle") return "Idle";
    if (idx < activeIndex) return "Completed";
    if (idx === activeIndex && simState === "Running") {
      return idx === 2 ? "Reviewing" : "Analyzing";
    }
    if (idx === activeIndex && simState === "Paused") return "Paused";
    return "Idle";
  };

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "AI War Room" },
          { label: "Multi-Agent War Room" },
        ]}
        title="Multi-Agent War Room"
        subtitle="Watch specialized Clash AI agents inspect the enemy base, challenge risks, and assemble a consensus battle plan."
        badge={{ label: "Simulated Demo Activity", tone: "elixir" }}
        actions={
          <>
            {simState === "Idle" || simState === "Completed" ? (
              <GameButton variant="gold" onClick={handleStart}>
                <Play className="w-4 h-4" /> Start Analysis
              </GameButton>
            ) : (
              <GameButton variant="stone" onClick={handlePauseResume}>
                {simState === "Running" ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                {simState === "Running" ? "Pause" : "Resume"}
              </GameButton>
            )}
            <GameButton variant="wood" onClick={handleRestart}>
              <RotateCcw className="w-4 h-4" /> Restart
            </GameButton>
            <GameButton
              variant={strategyApproved ? "green" : "gold"}
              onClick={handleApprove}
              disabled={activeIndex < WAR_ROOM_AGENTS.length}
            >
              <CheckCircle2 className="w-4 h-4" />
              {strategyApproved ? "Strategy Approved" : "Approve Final Strategy"}
            </GameButton>
          </>
        }
      />

      {/* Wooden War Table Collaboration Pipeline */}
      <GamePanel variant="wood" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-display text-xl text-[#FFD97D] coc-text-shadow">
            Agent Collaboration Pipeline
          </h2>
          <GameBadge tone={simState === "Completed" ? "green" : "gold"}>
            Pipeline: {simState} ({Math.min(activeIndex, WAR_ROOM_AGENTS.length)}/{WAR_ROOM_AGENTS.length})
          </GameBadge>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          {WAR_ROOM_AGENTS.map((agent, idx) => {
            const Icon = AGENT_ICONS[agent.id] || Crown;
            const status = getStatus(idx);
            const active = status === "Analyzing" || status === "Reviewing";
            return (
              <motion.div
                key={agent.id}
                animate={active ? { scale: [1, 1.03, 1] } : { scale: 1 }}
                transition={{ repeat: active ? Infinity : 0, duration: 1.1 }}
                className={`relative rounded-xl p-3 border-2 transition-all ${
                  status === "Completed"
                    ? "bg-[#23432E] border-[#75A947]"
                    : active
                    ? "bg-[#3C2819] border-[#F5BD45] shadow-lg"
                    : "bg-[#4A2B18]/75 border-[#8A5432]"
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div
                    className="w-8 h-8 rounded-lg flex items-center justify-center text-[#1B130B] font-black shadow"
                    style={{ backgroundColor: agent.color }}
                  >
                    <Icon className="w-4 h-4" />
                  </div>
                  <span
                    className={`text-[10px] font-black uppercase px-2 py-0.5 rounded-full ${
                      status === "Completed"
                        ? "bg-[#75A947] text-white"
                        : active
                        ? "bg-[#F5BD45] text-[#352012]"
                        : "bg-[#2E1A0E] text-[#D7C4AD]"
                    }`}
                  >
                    {status}
                  </span>
                </div>
                <p className="font-display text-sm text-[#FFF9E8] leading-tight">{agent.name}</p>
                <p className="text-[11px] font-bold text-[#E6CFAF] mt-0.5">{agent.role}</p>
              </motion.div>
            );
          })}
        </div>
        <ProgressBar value={Math.min(activeIndex, WAR_ROOM_AGENTS.length)} max={WAR_ROOM_AGENTS.length} tone="gold" height="h-2.5" />
      </GamePanel>

      {/* Agent Output Cards + Comms Timeline */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-7 space-y-3">
          {WAR_ROOM_AGENTS.map((agent, idx) => {
            const Icon = AGENT_ICONS[agent.id] || Crown;
            const status = getStatus(idx);
            const unlocked = idx < activeIndex || simState === "Completed";
            const expanded = expandedIds.includes(agent.id);

            return (
              <GamePanel key={agent.id} variant="forest" className="space-y-2.5">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <div
                      className="w-10 h-10 rounded-xl flex items-center justify-center text-[#1B130B] shrink-0 shadow"
                      style={{ backgroundColor: agent.color }}
                    >
                      <Icon className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <h3 className="font-display text-lg text-[#FFF9E8]">{agent.name}</h3>
                        <GameBadge tone={unlocked ? "green" : "dark"}>{status}</GameBadge>
                      </div>
                      <p className="text-xs font-bold text-[#CBE4B6] mt-0.5">
                        {unlocked ? agent.summary : "Waiting for upstream agent handoff..."}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={() => toggleExpand(agent.id)}
                    className="p-1.5 rounded-lg bg-[#1A3323] border border-[#497A4A] text-[#FFD97D] hover:bg-[#315B35]"
                  >
                    {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>
                </div>

                {expanded && unlocked && (
                  <div className="pt-2 border-t border-[#497A4A]/60 space-y-1.5">
                    {agent.reasoning.map((line, i) => (
                      <div key={i} className="flex items-start gap-2 text-xs font-semibold text-[#E8F4DD]">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#F5BD45] mt-1.5 shrink-0" />
                        <span>{line}</span>
                      </div>
                    ))}
                  </div>
                )}
              </GamePanel>
            );
          })}
        </div>

        {/* Right: Comms Timeline + Final Summary */}
        <div className="xl:col-span-5 space-y-4">
          <GamePanel variant="parchment" className="space-y-3">
            <div className="flex items-center justify-between border-b-2 border-[#D7C08E] pb-2">
              <h2 className="font-display text-lg text-[#352012] flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-[#70452B]" /> Agent Comms Timeline
              </h2>
              <span className="text-[10px] font-black uppercase px-2 py-0.5 rounded bg-[#70452B] text-[#FFD97D]">
                {backendStatus === "online" && liveExecution?.messages?.length ? "Live Debate Log" : "Demo Log"}
              </span>
            </div>

            <div className="space-y-2.5 max-h-[340px] overflow-y-auto pr-1">
              {(backendStatus === "online" && liveExecution?.messages?.length
                ? liveExecution.messages.map((m, i) => ({
                    id: m.id || `lm-${i}`,
                    from: m.payload?.structured?.sender_agent || m.agent_name,
                    to: m.payload?.structured?.recipient_agent || "chief_reviewer",
                    time: m.payload?.structured ? `Round ${m.payload.structured.debate_round}` : `#${i + 1}`,
                    message: m.content,
                  }))
                : AGENT_COMMS_TIMELINE
              ).map((c, idx) => {
                const visible = idx <= activeIndex;
                return (
                  <div
                    key={c.id}
                    className={`p-2.5 rounded-xl border transition-opacity ${
                      visible
                        ? "bg-white/75 border-[#C9A86A] opacity-100"
                        : "bg-white/30 border-[#D7C08E] opacity-40"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2 text-[11px] font-black text-[#70452B]">
                      <span>{c.from} → {c.to}</span>
                      <span className="px-1.5 py-0.5 rounded bg-[#F5BD45]/40 text-[#352012]">{c.time}</span>
                    </div>
                    <p className="text-xs font-bold text-[#352012] mt-1">{c.message}</p>
                  </div>
                );
              })}
            </div>
          </GamePanel>

          <GamePanel variant="wood" className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-lg text-[#FFD97D]">Final Strategy Consensus</h2>
              <GameBadge tone={strategyApproved ? "green" : "gold"}>
                {strategyApproved ? "Chief Approved" : "Awaiting Sign-Off"}
              </GameBadge>
            </div>
            <p className="text-sm font-extrabold text-[#FFF9E8]">
              Queen Charge Hydra + Battle Blimp Clone (84% Demo Projection)
            </p>
            <p className="text-xs font-semibold text-[#E6CFAF]">
              9:30 Queen Charge removes Eagle & CC, followed by 12:00 Dragon/Dragon Rider push and Eternal Tome Blimp over Town Hall + Monolith.
            </p>
            <div className="flex flex-wrap gap-2 pt-1">
              <Link to="/war-room/explainable">
                <GameButton variant="stone" size="sm">Inspect Reasoning</GameButton>
              </Link>
              <Link to="/battle/blueprint">
                <GameButton variant="green" size="sm">
                  Open Blueprint <ArrowRight className="w-3.5 h-3.5" />
                </GameButton>
              </Link>
            </div>
          </GamePanel>
        </div>
      </div>
    </div>
  );
}
