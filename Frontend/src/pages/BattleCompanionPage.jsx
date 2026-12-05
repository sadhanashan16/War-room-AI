import React from "react";
import { Link } from "react-router-dom";
import { Bot, Sparkles, AlertTriangle, CheckCircle2, Map, ListChecks, Play, Pause } from "lucide-react";
import { useApp } from "../context/AppContext";
import { ATTACK_STEPS } from "../data/mockStrategies";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

export default function BattleCompanionPage() {
  const {
    companionOpen,
    setCompanionOpen,
    setCompanionMinimized,
    companionPaused,
    setCompanionPaused,
    currentAttackStep,
    setCurrentAttackStep,
    completedAttackSteps,
    toggleAttackStepComplete,
    backendStatus,
    liveStrategy,
  } = useApp();

  const stepsSource = liveStrategy?.steps?.length
    ? liveStrategy.steps.map((s) => ({
        step: s.step_number,
        phase: s.phase || "Attack",
        title: s.unit_name || `Step ${s.step_number}`,
        description: s.action || s.explanation || s.purpose || "Execute deployment step.",
        troops: s.unit_name
          ? `${s.quantity ? `${s.quantity}× ` : ""}${s.unit_name}`
          : "Tactical",
        spells: s.unit_type === "spell" ? (s.unit_name || "Spell") : "None",
        warning: s.timing_cue || s.purpose || "Watch Clan Castle & high-DPS defenses.",
      }))
    : ATTACK_STEPS;
  const activeCue = stepsSource[currentAttackStep] || stepsSource[0];

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Battle Command" },
          { label: "Battle Companion" },
        ]}
        title="Battle Companion"
        subtitle="Compact, floating tactical assistant that delivers step-by-step deployment reminders over your Blueprint or Attack Progress view."
        badge={{
          label: backendStatus === "online" && liveStrategy ? "Live Backend Companion" : "Major USP • Contextual Demo",
          tone: backendStatus === "online" ? "green" : "gold",
        }}
        actions={
          <>
            <GameButton
              variant={companionOpen ? "green" : "gold"}
              onClick={() => {
                if (!companionOpen) {
                  setCompanionOpen(true);
                  setCompanionMinimized(false);
                  window.dispatchEvent(new CustomEvent("warroom:popout-companion"));
                } else {
                  setCompanionOpen(false);
                }
              }}
            >
              <Bot className="w-4 h-4" />
              {companionOpen ? "Hide Floating Popup" : "Launch Floating Popup"}
            </GameButton>
            <GameButton
              variant="gold"
              onClick={() => window.dispatchEvent(new CustomEvent("warroom:popout-companion"))}
            >
              Pop Out Over Game Window
            </GameButton>
            <Link to="/battle/blueprint">
              <GameButton variant="stone">
                <Map className="w-4 h-4" /> Test Over Blueprint
              </GameButton>
            </Link>
          </>
        }
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Live Companion Card Preview */}
        <GamePanel variant="wood" className="lg:col-span-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
              <Sparkles className="w-5 h-5" /> Active Companion Cue Preview
            </h2>
            <GameBadge tone={companionPaused ? "stone" : "green"}>
              {companionPaused ? "Paused" : `Step ${activeCue.step} Active`}
            </GameBadge>
          </div>

          <div className="coc-parchment p-4 space-y-2">
            <p className="text-xs font-black uppercase tracking-wider text-[#8C4D14]">
              STEP {activeCue.step} — {(activeCue.phase || "Attack").toUpperCase()}
            </p>
            <h3 className="font-display text-2xl text-[#352012]">{activeCue.title}</h3>
            <p className="text-sm font-extrabold text-[#352012]">{activeCue.description}</p>
            <div className="flex flex-wrap gap-2 pt-1 text-xs font-bold">
              <span className="px-2.5 py-1 rounded bg-[#70452B]/15 text-[#5D3319]">
                Deploy: {activeCue.troops}
              </span>
              <span className="px-2.5 py-1 rounded bg-[#B65BDF]/15 text-[#57234F]">
                Spells: {activeCue.spells}
              </span>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-[#D84B42]/25 border border-[#D84B42] flex items-start gap-2.5">
            <AlertTriangle className="w-5 h-5 text-[#FFB4AF] shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-black uppercase text-[#FFD0CC]">Tactical Warning</p>
              <p className="text-sm font-bold text-white">{activeCue.warning}</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <GameButton variant="gold" onClick={() => setCompanionOpen(true)}>
              Pop Out Companion
            </GameButton>
            <GameButton variant="stone" onClick={() => setCompanionPaused((p) => !p)}>
              {companionPaused ? <Play className="w-4 h-4" /> : <Pause className="w-4 h-4" />}
              {companionPaused ? "Resume" : "Pause"}
            </GameButton>
            <Link to="/battle/progress">
              <GameButton variant="green">
                <ListChecks className="w-4 h-4" /> Open Progress Tracker
              </GameButton>
            </Link>
          </div>
        </GamePanel>

        {/* All Contextual Cue Triggers */}
        <GamePanel variant="forest" className="lg:col-span-6 space-y-3">
          <h2 className="font-display text-xl text-[#FFD97D]">Contextual Cue Deck (Click to Preview)</h2>
          <p className="text-xs font-semibold text-[#CBE4B6]">
            Note: All messages are contextual simulated cues derived from your selected blueprint—no live game client hook is used.
          </p>
          <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
            {stepsSource.map((st, idx) => {
              const done = completedAttackSteps.includes(st.step);
              const active = idx === currentAttackStep;
              return (
                <div
                  key={st.step}
                  onClick={() => setCurrentAttackStep(idx)}
                  className={`cursor-pointer p-3 rounded-xl border-2 flex items-center justify-between gap-3 transition-all ${
                    active
                      ? "bg-[#315B35] border-[#F5BD45]"
                      : "bg-[#15281C] border-[#3E6444] hover:border-[#9BE2FF]"
                  }`}
                >
                  <div className="min-w-0">
                    <p className="text-xs font-black text-[#FFD97D]">
                      STEP {st.step} — {(st.title || `Step ${st.step}`).toUpperCase()}
                    </p>
                    <p className="text-xs font-semibold text-[#E6F2D9] truncate">{st.description}</p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleAttackStepComplete(st.step);
                    }}
                    className={`px-2.5 py-1 rounded-lg text-xs font-extrabold shrink-0 flex items-center gap-1 ${
                      done ? "bg-[#75A947] text-white" : "bg-[#274A33] text-[#CBE4B6]"
                    }`}
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    {done ? "Done" : "Mark"}
                  </button>
                </div>
              );
            })}
          </div>
        </GamePanel>
      </div>
    </div>
  );
}
