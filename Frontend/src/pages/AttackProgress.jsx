import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import {
  CheckCircle2,
  Circle,
  Star,
  Bot,
  RotateCcw,
  Play,
  Pause,
  AlertTriangle,
  Map,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { ATTACK_STEPS } from "../data/mockStrategies";
import { PageHeader, GamePanel, GameButton, GameBadge, ProgressBar } from "../components/game-ui/GameUI";

export default function AttackProgress() {
  const {
    completedAttackSteps,
    toggleAttackStepComplete,
    currentAttackStep,
    setCurrentAttackStep,
    resetAttackProgress,
    setCompanionOpen,
    setCompanionMinimized,
    activeStrategy,
    addToast,
    backendStatus,
    liveBattle,
    liveStrategy,
  } = useApp();

  const [manualDestruction, setManualDestruction] = useState(0);
  const [simPlaying, setSimPlaying] = useState(false);

  // Sync simulated destruction with completed steps if user hasn't dragged manually past it
  const stepDerivedDestruction =
    completedAttackSteps.length === 0
      ? 0
      : ATTACK_STEPS.filter((s) => completedAttackSteps.includes(s.step)).slice(-1)[0]?.expectedDestruction || 0;

  const destruction = Math.max(manualDestruction, stepDerivedDestruction);
  const stars = destruction === 100 ? 3 : destruction >= 50 ? 2 : destruction > 0 ? 1 : 0;

  useEffect(() => {
    if (!simPlaying) return;
    const timer = setTimeout(() => {
      const nextStep = ATTACK_STEPS.find((s) => !completedAttackSteps.includes(s.step));
      if (nextStep) {
        toggleAttackStepComplete(nextStep.step);
        if (completedAttackSteps.length + 1 >= ATTACK_STEPS.length) {
          setSimPlaying(false);
          addToast("Simulated Attack Complete", "3 Stars (100%) recorded in demo tracker!", "gold");
        }
      } else {
        setSimPlaying(false);
      }
    }, 1200);
    return () => clearTimeout(timer);
  }, [simPlaying, completedAttackSteps, toggleAttackStepComplete, addToast]);

  const currentStage = ATTACK_STEPS[currentAttackStep] || ATTACK_STEPS[0];

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Battle Command" },
          { label: "Attack Progress" },
        ]}
        title="Attack Guidance & Progress Tracker"
        subtitle="Follow your 7-phase strategy checklist and simulate attack completion manually."
        badge={{ label: "Manual / Demo Simulation", tone: "sky" }}
        actions={
          <>
            <GameButton
              variant="gold"
              onClick={() => {
                setCompanionOpen(true);
                setCompanionMinimized(false);
              }}
            >
              <Bot className="w-4 h-4" /> Open Battle Companion
            </GameButton>
            <GameButton variant="green" onClick={() => setSimPlaying((p) => !p)}>
              {simPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              {simPlaying ? "Pause Sim" : "Simulate Sequence"}
            </GameButton>
            <GameButton
              variant="stone"
              onClick={() => {
                setSimPlaying(false);
                setManualDestruction(0);
                resetAttackProgress();
              }}
            >
              <RotateCcw className="w-4 h-4" /> Reset
            </GameButton>
          </>
        }
      />

      {/* Top Live Status Summary */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[11px] font-black uppercase text-[#FFD97D]">Current Stage</p>
          <p className="font-display text-lg text-white mt-0.5 truncate">{currentStage.phase}</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[11px] font-black uppercase text-[#FFD97D]">Steps Completed</p>
          <p className="font-display text-2xl text-[#BEF28B]">
            {completedAttackSteps.length} / {ATTACK_STEPS.length}
          </p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[11px] font-black uppercase text-[#FFD97D]">Destruction %</p>
          <p className="font-display text-2xl text-[#9BE2FF]">{destruction}%</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[11px] font-black uppercase text-[#FFD97D]">Star Progress</p>
          <div className="flex items-center gap-1 mt-1">
            {[1, 2, 3].map((n) => (
              <Star
                key={n}
                className={`w-6 h-6 ${
                  n <= stars ? "text-[#F5BD45] fill-[#F5BD45]" : "text-[#4A2B18]"
                }`}
              />
            ))}
          </div>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5 col-span-2 lg:col-span-1">
          <p className="text-[11px] font-black uppercase text-[#FFD97D]">Spells Remaining</p>
          <p className="font-display text-2xl text-[#ECC3FF]">
            {Math.max(0, activeStrategy.spellsUsed - completedAttackSteps.length * 2)} / {activeStrategy.spellsUsed}
          </p>
        </GamePanel>
      </div>

      {/* Main Split: 7-Step Checklist + Manual Progress Controls */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <GamePanel variant="forest" className="xl:col-span-8 space-y-3">
          <div className="flex items-center justify-between border-b border-[#497A4A] pb-2">
            <h2 className="font-display text-xl text-[#FFD97D]">Interactive Attack Sequence</h2>
            <Link to="/battle/blueprint" className="text-xs font-extrabold text-[#9BE2FF] hover:underline flex items-center gap-1">
              <Map className="w-3.5 h-3.5" /> View Markers on Blueprint
            </Link>
          </div>

          <div className="space-y-2.5">
            {ATTACK_STEPS.map((step, idx) => {
              const done = completedAttackSteps.includes(step.step);
              const isCurrent = idx === currentAttackStep;
              return (
                <div
                  key={step.step}
                  onClick={() => setCurrentAttackStep(idx)}
                  className={`cursor-pointer p-3.5 rounded-xl border-2 transition-all flex items-start gap-3 ${
                    done
                      ? "bg-[#23432E] border-[#75A947]"
                      : isCurrent
                      ? "bg-[#3C2819] border-[#F5BD45]"
                      : "bg-[#15281C] border-[#3E6444] hover:border-[#9BE2FF]"
                  }`}
                >
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleAttackStepComplete(step.step);
                    }}
                    className="mt-0.5 shrink-0"
                    aria-label={`Toggle step ${step.step}`}
                  >
                    {done ? (
                      <CheckCircle2 className="w-6 h-6 text-[#9FE062]" />
                    ) : (
                      <Circle className="w-6 h-6 text-[#D7E8CA]/60 hover:text-[#F5BD45]" />
                    )}
                  </button>
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-sm font-extrabold text-[#FFF9E8]">
                        {step.step}. {step.title}
                      </span>
                      <GameBadge tone={done ? "green" : isCurrent ? "gold" : "dark"}>
                        {step.phase}
                      </GameBadge>
                    </div>
                    <p className="text-xs font-semibold text-[#D7E8CA] mt-1">{step.description}</p>
                    <div className="flex flex-wrap items-center gap-3 mt-2 text-[11px] font-bold">
                      <span className="text-[#FFD97D]">Troops: {step.troops}</span>
                      <span className="text-[#ECC3FF]">Spells: {step.spells}</span>
                    </div>
                    <div className="mt-2 p-2 rounded-lg bg-[#D84B42]/20 border border-[#D84B42]/50 text-[11px] font-bold text-[#FFE3E1] flex items-center gap-1.5">
                      <AlertTriangle className="w-3.5 h-3.5 text-[#FF9D96] shrink-0" />
                      {step.warning}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </GamePanel>

        <div className="xl:col-span-4 space-y-4">
          <GamePanel variant="parchment" className="space-y-3">
            <h2 className="font-display text-lg text-[#352012]">Manual Progress Controls</h2>
            <p className="text-xs font-bold text-[#5C3A23]">
              Adjust simulated destruction percentage or check off steps on the left to update stars and resources.
            </p>
            <div className="space-y-2">
              <div className="flex justify-between text-xs font-black text-[#352012]">
                <span>Simulated Destruction</span>
                <span>{destruction}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={destruction}
                onChange={(e) => setManualDestruction(Number(e.target.value))}
                className="w-full accent-[#75A947] cursor-pointer"
              />
              <ProgressBar value={destruction} max={100} tone="green" height="h-3" />
            </div>

            <div className="pt-2 border-t border-[#D7C08E] space-y-2 text-xs font-bold text-[#352012]">
              <p>Heroes Deployed: {completedAttackSteps.length >= 2 ? "Queen + King" : "Pending"} {completedAttackSteps.length >= 4 ? "+ Warden" : ""} {completedAttackSteps.length >= 6 ? "+ RC" : ""}</p>
              <p>Remaining Steps: {ATTACK_STEPS.length - completedAttackSteps.length}</p>
            </div>
          </GamePanel>

          <GamePanel variant="wood" className="space-y-3">
            <h2 className="font-display text-lg text-[#FFD97D]">Simulated Attack Timeline</h2>
            <div className="space-y-2 text-xs">
              {ATTACK_STEPS.map((st) => {
                const done = completedAttackSteps.includes(st.step);
                return (
                  <div key={st.step} className="flex items-center justify-between gap-2">
                    <span className={done ? "text-[#BEF28B] font-extrabold" : "text-[#E6CFAF] font-semibold"}>
                      {st.step}. {st.phase}
                    </span>
                    <span className="font-black text-[#FFD97D]">{st.expectedDestruction}%</span>
                  </div>
                );
              })}
            </div>
          </GamePanel>
        </div>
      </div>
    </div>
  );
}
