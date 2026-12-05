import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Brain, AlertTriangle, Sparkles, ArrowRight, CheckCircle2, RefreshCw } from "lucide-react";
import { BEHAVIOR_INSIGHTS } from "../data/mockAttacks";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";
import { useApp } from "../context/AppContext";
import { warroomApi } from "../services/apiClient";

export default function BehaviorAnalysis() {
  const { backendStatus, liveBehavior, refreshBackendData, addToast } = useApp();
  const [analyzing, setAnalyzing] = useState(false);

  const runLiveBehavior = async () => {
    setAnalyzing(true);
    try {
      await warroomApi.analyzeBehavior();
      await refreshBackendData();
      addToast("Behavior Analyzed", "Updated behavior profile from stored attack history.", "green");
    } catch (err) {
      addToast("Analysis Failed", err.message, "red");
    } finally {
      setAnalyzing(false);
    }
  };

  const habits = liveBehavior?.attacks_analyzed > 0
    ? [
        ...(liveBehavior.frequent_strategies || []).map((s) => ({
          label: "Frequent Strategy",
          value: `${s.strategy} (${s.count}x)`,
          note: "Computed from stored attack_history.",
        })),
        ...(liveBehavior.repeated_mistakes || []).map((m) => ({
          label: "Repeated Mistake",
          value: `${m.mistake} (${m.count}x)`,
          note: "Flagged by statistical behavior analyzer.",
        })),
      ]
    : BEHAVIOR_INSIGHTS.habits;

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Player Intelligence" },
          { label: "Behavior & Strategy Analysis" },
        ]}
        title="Behavior & Strategy Analysis"
        subtitle="Identify recurring deployment habits, spell timing patterns, and high-leverage improvement opportunities."
        badge={{
          label: backendStatus === "online" && liveBehavior ? `Live Backend (${liveBehavior.attacks_analyzed} battles)` : "Illustrative Demo Stats",
          tone: backendStatus === "online" ? "green" : "sky",
        }}
        actions={
          <div className="flex flex-wrap gap-2">
            {backendStatus === "online" && (
              <GameButton variant="sky" onClick={runLiveBehavior} disabled={analyzing}>
                <RefreshCw className={`w-4 h-4 ${analyzing ? "animate-spin" : ""}`} />
                {analyzing ? "Analyzing..." : "Analyze History"}
              </GameButton>
            )}
            <Link to="/intelligence/adaptive">
              <GameButton variant="gold">
                See Adaptive Adjustments <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
          </div>
        }
      />

      {/* Player Habits & Strategy Weaknesses */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <GamePanel variant="forest" className="lg:col-span-6 space-y-3">
          <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <Brain className="w-5 h-5" /> Player Behavior Insights
          </h2>
          <div className="space-y-2.5">
            {habits.map((h, i) => (
              <div key={i} className="p-3 rounded-xl bg-[#15281C] border border-[#3E6444]">
                <p className="text-[11px] font-black uppercase text-[#9BE2FF]">{h.label}</p>
                <p className="text-sm font-extrabold text-[#FFF9E8] mt-0.5">{h.value}</p>
                <p className="text-xs font-semibold text-[#CBE4B6] mt-0.5">{h.note}</p>
              </div>
            ))}
          </div>
        </GamePanel>

        <GamePanel variant="wood" className="lg:col-span-6 space-y-3">
          <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-[#FF9B94]" /> Recurring Strategic Weaknesses
          </h2>
          <div className="space-y-2.5">
            {BEHAVIOR_INSIGHTS.weaknesses.map((w, i) => (
              <div key={i} className="p-3 rounded-xl bg-[#4A2B18] border border-[#D84B42]/70">
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm font-extrabold text-[#FFF9E8]">{w.title}</p>
                  <GameBadge tone="red">{w.impact}</GameBadge>
                </div>
                <p className="text-xs font-semibold text-[#F7EED7] mt-1">{w.detail}</p>
              </div>
            ))}
          </div>
        </GamePanel>
      </div>

      {/* Personalized Improvement Opportunities */}
      <GamePanel variant="parchment" className="space-y-4">
        <div className="flex items-center justify-between border-b-2 border-[#D7C08E] pb-2">
          <h2 className="font-display text-xl text-[#352012] flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-[#B77B25]" /> Personalized Improvement Opportunities
          </h2>
          <span className="text-xs font-black text-[#315B35]">Tied to Demo Match Logs</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {BEHAVIOR_INSIGHTS.opportunities.map((op, i) => (
            <div key={i} className="p-4 rounded-xl bg-white/75 border border-[#C9A86A] flex flex-col justify-between gap-3">
              <div className="space-y-1.5">
                <p className="text-sm font-extrabold text-[#352012] leading-snug">
                  “{op.insight}”
                </p>
                <p className="text-xs font-black text-[#8C4D14]">{op.stat}</p>
              </div>
              <div className="pt-2 border-t border-[#D7C08E] flex items-start gap-1.5 text-xs font-bold text-[#315B35]">
                <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{op.action}</span>
              </div>
            </div>
          ))}
        </div>
      </GamePanel>
    </div>
  );
}
