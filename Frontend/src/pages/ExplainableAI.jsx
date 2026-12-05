import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import {
  Lightbulb,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  ChevronDown,
  ChevronUp,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { EXPLAINABLE_AI_DATA } from "../data/mockStrategies";
import { WAR_ROOM_AGENTS } from "../data/mockAgents";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

const FACTOR_CHART_DATA = [
  { factor: "Base Vulnerability", impact: 32 },
  { factor: "Army Synergy", impact: 26 },
  { factor: "Player History", impact: 18 },
  { factor: "Risk Mitigation", impact: 8 },
];

export default function ExplainableAI() {
  const {
    activeStrategy,
    strategyApproved,
    setStrategyApproved,
    addToast,
    backendStatus,
    liveStrategy,
    liveExplanations,
    approveRealStrategy,
  } = useApp();
  const [openAgent, setOpenAgent] = useState("critic");

  const hasLive = backendStatus === "online" && liveExplanations.length > 0;
  const rejectedList =
    hasLive && liveStrategy?.alternatives?.length
      ? liveStrategy.alternatives.map((a) => ({
          name: a.name,
          pros: [a.rationale || `Style: ${a.attack_style}`],
          cons: [a.rejected_reason || `Score: ${a.score}`],
          reasonRejected: a.rejected_reason || `Scored ${a.score} below ${liveStrategy.name}`,
        }))
      : EXPLAINABLE_AI_DATA.rejectedAlternatives;

  const evidenceList = hasLive
    ? liveExplanations.flatMap((e) => e.supporting_observations || []).slice(0, 6)
    : EXPLAINABLE_AI_DATA.evidence;

  const risksList = hasLive
    ? Array.from(new Set(liveExplanations.flatMap((e) => e.potential_risks || []))).slice(0, 6)
    : EXPLAINABLE_AI_DATA.risks;

  const uncertaintiesList = hasLive
    ? [
        `Confidence is estimated (${liveExplanations.find((e) => e.confidence != null)?.confidence ?? "N/A"}), not calibrated probability.`,
        `Source: ${liveStrategy?.source || "mock_llm"}`,
      ]
    : EXPLAINABLE_AI_DATA.uncertainties;

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "AI War Room" },
          { label: "Explainable AI" },
        ]}
        title="Explainable AI Dashboard"
        subtitle="Transparent, evidence-backed strategic factors explaining why this attack plan beat alternatives."
        badge={{
          label: backendStatus === "online" && liveExplanations.length
            ? `Backend Live • ${liveExplanations.length} Explanations`
            : "Major USP • Evidence View",
          tone: backendStatus === "online" ? "green" : "gold",
        }}
        actions={
          <>
            <GameButton
              variant={strategyApproved ? "green" : "gold"}
              onClick={async () => {
                if (backendStatus === "online" && liveStrategy?.id && !strategyApproved) {
                  await approveRealStrategy(liveStrategy.id);
                  return;
                }
                setStrategyApproved((s) => !s);
                addToast(
                  strategyApproved ? "Approval Revoked" : "Strategy Approved",
                  strategyApproved ? "Marked for review." : "Ready for Blueprint execution.",
                  strategyApproved ? "sky" : "green"
                );
              }}
            >
              <ShieldCheck className="w-4 h-4" />
              {strategyApproved ? "Approved by Chief" : "Approve Recommendation"}
            </GameButton>
            <Link to="/battle/blueprint">
              <GameButton variant="green">
                Launch Blueprint <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
          </>
        }
      />

      {/* Final Recommendation Banner */}
      <GamePanel variant="wood" className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <GameBadge tone="gold">Final AI Recommendation</GameBadge>
            <GameBadge tone={strategyApproved ? "green" : "sky"}>
              Human Status: {strategyApproved ? "Approved" : "Pending Sign-Off"}
            </GameBadge>
          </div>
          <h2 className="font-display text-2xl sm:text-3xl text-[#FFF9E8] coc-text-shadow">
            {activeStrategy.name}
          </h2>
          <p className="text-xs sm:text-sm font-bold text-[#E6CFAF]">
            {activeStrategy.approach.direction} • Projected {activeStrategy.threeStarProb}% 3-Star Confidence (Demo)
          </p>
        </div>

        <div className="flex items-center gap-4 shrink-0">
          <div className="p-3 rounded-xl bg-[#4A2B18] border border-[#F5BD45]/60 text-center">
            <p className="text-[10px] font-black uppercase text-[#FFD97D]">Confidence</p>
            <p className="font-display text-2xl text-[#BEF28B]">{activeStrategy.threeStarProb}%</p>
          </div>
          <div className="p-3 rounded-xl bg-[#4A2B18] border border-[#A66B3D] text-center">
            <p className="text-[10px] font-black uppercase text-[#E6CFAF]">Avg Destruction</p>
            <p className="font-display text-2xl text-[#9BE2FF]">{activeStrategy.avgDestruction}%</p>
          </div>
        </div>
      </GamePanel>

      {/* Why This Strategy + Chart */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <GamePanel variant="parchment" className="xl:col-span-7 space-y-3">
          <h2 className="font-display text-xl text-[#352012] flex items-center gap-2">
            <Lightbulb className="w-5 h-5 text-[#B77B25]" /> Why This Strategy Won
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {EXPLAINABLE_AI_DATA.whyFactors.map((f, i) => (
              <div key={i} className="p-3 rounded-xl bg-white/75 border border-[#C9A86A]">
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="text-xs font-black text-[#352012]">{f.title}</span>
                  <span className="text-[11px] font-black px-2 py-0.5 rounded bg-[#75A947] text-white">
                    {f.score}
                  </span>
                </div>
                <p className="text-xs font-bold text-[#4A2E1A] leading-snug">{f.detail}</p>
              </div>
            ))}
          </div>
        </GamePanel>

        <GamePanel variant="forest" className="xl:col-span-5 space-y-3">
          <h2 className="font-display text-lg text-[#FFD97D]">Decision Impact Breakdown (%)</h2>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={FACTOR_CHART_DATA} layout="vertical" margin={{ left: 16, right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3E6444" />
                <XAxis type="number" stroke="#CBE4B6" fontSize={11} />
                <YAxis type="category" dataKey="factor" stroke="#FFF9E8" fontSize={11} width={115} />
                <Tooltip
                  contentStyle={{ backgroundColor: "#1B3424", borderColor: "#F5BD45", borderRadius: 12, color: "#FFF9E8" }}
                />
                <Bar dataKey="impact" fill="#F5BD45" radius={[0, 8, 8, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GamePanel>
      </div>

      {/* Agent Reasoning Breakdown */}
      <GamePanel variant="forest" className="space-y-3">
        <h2 className="font-display text-xl text-[#FFD97D]">Agent Reasoning Breakdown</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {WAR_ROOM_AGENTS.map((ag) => {
            const isOpen = openAgent === ag.id;
            return (
              <div key={ag.id} className="rounded-xl bg-[#15281C] border border-[#3E6444] overflow-hidden">
                <button
                  onClick={() => setOpenAgent(isOpen ? "" : ag.id)}
                  className="w-full p-3 flex items-center justify-between gap-2 text-left hover:bg-[#1E3A28]"
                >
                  <div>
                    <span className="text-sm font-extrabold text-[#FFF9E8]">{ag.name}</span>
                    <p className="text-xs font-semibold text-[#CBE4B6]">{ag.role}</p>
                  </div>
                  {isOpen ? <ChevronUp className="w-4 h-4 text-[#FFD97D]" /> : <ChevronDown className="w-4 h-4 text-[#FFD97D]" />}
                </button>
                {isOpen && (
                  <div className="px-3 pb-3 pt-1 border-t border-[#3E6444]/60 space-y-1.5">
                    {ag.reasoning.map((r, i) => (
                      <p key={i} className="text-xs font-semibold text-[#E8F4DD]">• {r}</p>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </GamePanel>

      {/* Decision Comparison (Rejected Alternatives) */}
      <GamePanel variant="wood" className="space-y-3">
        <h2 className="font-display text-xl text-[#FFD97D]">Decision Comparison & Rejected Alternatives</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {rejectedList.map((alt) => (
            <div key={alt.name} className="p-4 rounded-xl bg-[#4A2B18] border border-[#A66B3D] space-y-2">
              <div className="flex items-center justify-between gap-2">
                <h3 className="font-display text-lg text-[#FFF9E8]">{alt.name}</h3>
                <GameBadge tone="red">Rejected</GameBadge>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <p className="font-black text-[#BEF28B] mb-1">Advantages</p>
                  {alt.pros.map((p, i) => <p key={i} className="text-[#E6F2D9]">+ {p}</p>)}
                </div>
                <div>
                  <p className="font-black text-[#FFB4AF] mb-1">Disadvantages</p>
                  {alt.cons.map((c, i) => <p key={i} className="text-[#FFE3E1]">- {c}</p>)}
                </div>
              </div>
              <div className="pt-2 border-t border-[#A66B3D]/50 text-xs font-bold text-[#FFD97D]">
                Reason Rejected: {alt.reasonRejected}
              </div>
            </div>
          ))}
        </div>
      </GamePanel>

      {/* Evidence, Uncertainties, Risks */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GamePanel variant="forest" className="space-y-2.5">
          <h3 className="font-display text-lg text-[#BEF28B] flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" /> Supporting Evidence
          </h3>
          {evidenceList.map((e, i) => (
            <p key={i} className="text-xs font-semibold text-[#E6F2D9] p-2 rounded-lg bg-[#15281C]">
              {e}
            </p>
          ))}
        </GamePanel>

        <GamePanel variant="forest" className="space-y-2.5">
          <h3 className="font-display text-lg text-[#9BE2FF] flex items-center gap-2">
            <HelpCircle className="w-4 h-4" /> Uncertainties
          </h3>
          {uncertaintiesList.map((u, i) => (
            <p key={i} className="text-xs font-semibold text-[#DDF5FF] p-2 rounded-lg bg-[#15281C]">
              {u}
            </p>
          ))}
        </GamePanel>

        <GamePanel variant="forest" className="space-y-2.5">
          <h3 className="font-display text-lg text-[#FFB4AF] flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" /> Potential Risks
          </h3>
          {risksList.map((r, i) => (
            <p key={i} className="text-xs font-semibold text-[#FFE3E1] p-2 rounded-lg bg-[#15281C]">
              {r}
            </p>
          ))}
        </GamePanel>
      </div>
    </div>
  );
}
