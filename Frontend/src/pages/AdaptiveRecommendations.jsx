import React, { useState } from "react";
import { Link } from "react-router-dom";
import { RefreshCw, ArrowRight, Sparkles, History, CheckCircle2 } from "lucide-react";
import { ADAPTIVE_RECOMMENDATIONS } from "../data/mockAttacks";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";
import { useApp } from "../context/AppContext";
import { warroomApi } from "../services/apiClient";

export default function AdaptiveRecommendations() {
  const { addToast, backendStatus, liveRecommendations, refreshBackendData } = useApp();
  const [appliedIds, setAppliedIds] = useState(["ad-1", "ad-2"]);
  const [generating, setGenerating] = useState(false);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await warroomApi.generateRecommendations(15, 3);
      await refreshBackendData();
      addToast("Recommendations Generated", "Adaptive recommendations refreshed from backend.", "green");
    } catch (err) {
      addToast("Generation Failed", err.message, "red");
    } finally {
      setGenerating(false);
    }
  };

  const toggleApply = async (card) => {
    const exists = appliedIds.includes(card.id);
    setAppliedIds((prev) => (exists ? prev.filter((x) => x !== card.id) : [...prev, card.id]));
    if (backendStatus === "online" && typeof card.id === "number") {
      try {
        await warroomApi.submitRecFeedback(card.id, { accepted: !exists });
        await refreshBackendData();
      } catch {
        // ignore
      }
    }
    addToast(
      exists ? "Adjustment Reverted" : "Adaptive Rule Applied",
      `${card.category} updated.`,
      exists ? "sky" : "green"
    );
  };

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Player Intelligence" },
          { label: "Adaptive Recommendations" },
        ]}
        title="Adaptive AI Recommendations"
        subtitle="Conceptual visualization of how player attack outcomes refine future strategy recommendations over time."
        badge={{
          label: backendStatus === "online" ? `Backend Live • ${liveRecommendations.length} Recs` : "Major USP • Conceptual RL Demo",
          tone: backendStatus === "online" ? "green" : "elixir",
        }}
        actions={
          <div className="flex flex-wrap gap-2">
            {backendStatus === "online" && (
              <GameButton variant="sky" onClick={handleGenerate} disabled={generating}>
                <RefreshCw className={`w-4 h-4 ${generating ? "animate-spin" : ""}`} />
                {generating ? "Generating..." : "Generate Live Recs"}
              </GameButton>
            )}
            <Link to="/battle/strategy">
              <GameButton variant="gold">
                Apply to Strategy <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
          </div>
        }
      />

      {/* Conceptual RL Feedback Loop */}
      <GamePanel variant="wood" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <RefreshCw className="w-5 h-5" /> Conceptual Reinforcement Feedback Loop
          </h2>
          <GameBadge tone="sky">Frontend Concept Visualization (No Live RL Model)</GameBadge>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          {ADAPTIVE_RECOMMENDATIONS.loopSteps.map((st, idx) => (
            <div key={st.step} className="relative p-3 rounded-xl bg-[#4A2B18] border border-[#F5BD45]/60">
              <span className="text-[10px] font-black uppercase tracking-wider text-[#FFD97D]">
                Phase {idx + 1}
              </span>
              <p className="font-display text-base text-white mt-0.5">{st.step}</p>
              <p className="text-xs font-semibold text-[#F7EED7] mt-1">{st.detail}</p>
            </div>
          ))}
        </div>
      </GamePanel>

      {/* Adaptive Recommendation Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {(backendStatus === "online" && liveRecommendations.length
          ? liveRecommendations.map((r) => ({
              id: r.id,
              category: r.recommendation_type || "attack_style",
              impact: r.confidence != null ? `Est. ${Math.round(r.confidence * 100)}%` : "Rule-Based",
              previous: r.source,
              outcome: r.status,
              weakness: (r.risks || []).join("; ") || "None flagged",
              updated: `${r.title} — ${r.reason}`,
            }))
          : ADAPTIVE_RECOMMENDATIONS.cards
        ).map((card) => {
          const applied = appliedIds.includes(card.id);
          return (
            <GamePanel key={card.id} variant="forest" className="flex flex-col justify-between gap-4">
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <GameBadge tone="gold">{card.category}</GameBadge>
                  <span className="text-xs font-black text-[#BEF28B]">{card.impact}</span>
                </div>

                <div className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] text-xs space-y-1">
                  <p className="text-[#D7E8CA]"><span className="font-black text-[#FFD97D]">Previous Pick:</span> {card.previous}</p>
                  <p className="text-[#FFB4AF]"><span className="font-black">Demo Outcome:</span> {card.outcome}</p>
                  <p className="text-[#E6CFAF]"><span className="font-black">Weakness:</span> {card.weakness}</p>
                </div>

                <div className="p-3 rounded-xl bg-[#274A33] border border-[#75A947] text-xs space-y-1">
                  <p className="font-black text-[#BEF28B] flex items-center gap-1">
                    <Sparkles className="w-3.5 h-3.5" /> Updated Recommendation
                  </p>
                  <p className="font-extrabold text-white">{card.updated}</p>
                  <p className="text-[#D7E8CA]">{card.adjustment}</p>
                </div>
              </div>

              <GameButton
                variant={applied ? "green" : "gold"}
                size="sm"
                onClick={() => toggleApply(card)}
              >
                <CheckCircle2 className="w-4 h-4" />
                {applied ? "Active in Demo Profile" : "Adopt Adjustment"}
              </GameButton>
            </GamePanel>
          );
        })}
      </div>

      {/* Learning Evolution Timeline */}
      <GamePanel variant="parchment" className="space-y-3">
        <h2 className="font-display text-xl text-[#352012] flex items-center gap-2">
          <History className="w-5 h-5 text-[#70452B]" /> Recommendation Evolution Timeline
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {ADAPTIVE_RECOMMENDATIONS.timeline.map((t) => (
            <div key={t.version} className="p-3 rounded-xl bg-white/75 border border-[#C9A86A]">
              <p className="text-xs font-black text-[#8C4D14]">{t.version}</p>
              <p className="text-xs font-extrabold text-[#352012] mt-1">{t.change}</p>
              <p className="text-xs font-black text-[#315B35] mt-2">Result: {t.result}</p>
            </div>
          ))}
        </div>
      </GamePanel>
    </div>
  );
}
