import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Star, Filter, Eye, ArrowRight } from "lucide-react";
import { ATTACK_HISTORY } from "../data/mockAttacks";
import { EnemyWarBaseCanvas } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge, GameModal } from "../components/game-ui/GameUI";
import { useApp } from "../context/AppContext";

export default function AttackHistory() {
  const { backendStatus, liveHistory } = useApp();
  const [outcomeFilter, setOutcomeFilter] = useState("all"); // all | Victory | Failed 3-Star
  const [strategyFilter, setStrategyFilter] = useState("all");
  const [starFilter, setStarFilter] = useState("all");
  const [selectedAttack, setSelectedAttack] = useState(null);

  const historyItems = liveHistory.length
    ? liveHistory.map((h) => ({
        id: h.id,
        date: h.battle_date ? new Date(h.battle_date).toLocaleDateString() : "Recent",
        target: `Base #${h.enemy_base_id || h.battle_id} (TH${h.enemy_town_hall || "?"})`,
        strategy: h.strategy_name || "Custom Strategy",
        outcome: h.result === "win" ? "Victory" : "Failed 3-Star",
        stars: h.stars ?? 0,
        destruction: h.destruction_percentage ?? 0,
        notes: h.player_feedback || h.explanation_summary || "Recorded in backend attack_history.",
      }))
    : ATTACK_HISTORY;

  const strategies = ["all", ...Array.from(new Set(historyItems.map((a) => a.strategy)))];

  const filtered = historyItems.filter((a) => {
    if (outcomeFilter !== "all" && a.outcome !== outcomeFilter) return false;
    if (strategyFilter !== "all" && a.strategy !== strategyFilter) return false;
    if (starFilter !== "all" && a.stars !== Number(starFilter)) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Player Intelligence" },
          { label: "Attack History" },
        ]}
        title="Attack History Log"
        subtitle="Inspect past war attacks, compare actual results against AI recommendations, and review lessons learned."
        badge={{
          label: liveHistory.length ? `${liveHistory.length} Live Wars` : `${ATTACK_HISTORY.length} Sample Wars (${backendStatus})`,
          tone: liveHistory.length ? "green" : "sky",
        }}
        actions={
          <Link to="/intelligence/behavior">
            <GameButton variant="gold">
              Behavior Analysis <ArrowRight className="w-4 h-4" />
            </GameButton>
          </Link>
        }
      />

      {/* Filter Bar */}
      <GamePanel variant="wood" className="flex flex-wrap items-center gap-3">
        <span className="text-xs font-black uppercase text-[#FFD97D] flex items-center gap-1.5">
          <Filter className="w-4 h-4" /> Filters:
        </span>

        <select
          value={outcomeFilter}
          onChange={(e) => setOutcomeFilter(e.target.value)}
          className="rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-1.5 text-xs font-extrabold text-[#FFF9E8]"
        >
          <option value="all">All Outcomes</option>
          <option value="Victory">Successful (3-Star)</option>
          <option value="Failed 3-Star">Missed 3-Star</option>
        </select>

        <select
          value={strategyFilter}
          onChange={(e) => setStrategyFilter(e.target.value)}
          className="rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-1.5 text-xs font-extrabold text-[#FFF9E8]"
        >
          {strategies.map((s) => (
            <option key={s} value={s}>
              {s === "all" ? "All Strategies" : s}
            </option>
          ))}
        </select>

        <select
          value={starFilter}
          onChange={(e) => setStarFilter(e.target.value)}
          className="rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-1.5 text-xs font-extrabold text-[#FFF9E8]"
        >
          <option value="all">All Star Ratings</option>
          <option value="3">3 Stars Only</option>
          <option value="2">2 Stars Only</option>
        </select>
      </GamePanel>

      {/* History List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filtered.map((att) => (
          <GamePanel
            key={att.id}
            variant="forest"
            className="cursor-pointer hover:border-[#F5BD45] transition-colors space-y-3"
            onClick={() => setSelectedAttack(att)}
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <GameBadge tone={att.outcome === "Victory" ? "green" : "red"}>
                    {att.outcome}
                  </GameBadge>
                  <span className="text-xs font-bold text-[#CBE4B6]">{att.date}</span>
                </div>
                <h3 className="font-display text-xl text-[#FFF9E8] mt-1">
                  {att.baseName} <span className="text-sm text-[#FFD97D]">(TH{att.enemyTh})</span>
                </h3>
              </div>

              <div className="text-right">
                <div className="flex items-center gap-0.5 justify-end">
                  {[1, 2, 3].map((n) => (
                    <Star
                      key={n}
                      className={`w-4 h-4 ${
                        n <= att.stars ? "text-[#F5BD45] fill-[#F5BD45]" : "text-[#15281C]"
                      }`}
                    />
                  ))}
                </div>
                <p className="text-sm font-black text-[#9BE2FF] mt-0.5">{att.destruction}%</p>
              </div>
            </div>

            <div className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] text-xs space-y-1">
              <p className="font-extrabold text-[#FFD97D]">Strategy: {att.strategy}</p>
              <p className="font-semibold text-[#D7E8CA]">Army: {att.armySummary}</p>
              <p className="font-semibold text-[#BFE898]">
                AI Pick: {att.aiRecommendation} ({att.aiFollowed ? "Followed" : "Overridden"})
              </p>
            </div>

            <div className="flex items-center justify-between text-xs font-extrabold text-[#FFD97D]">
              <span>Click to inspect AI critique</span>
              <Eye className="w-4 h-4" />
            </div>
          </GamePanel>
        ))}
      </div>

      {/* Detailed Attack Modal */}
      <GameModal
        open={Boolean(selectedAttack)}
        onClose={() => setSelectedAttack(null)}
        title={selectedAttack ? `${selectedAttack.baseName} — Attack Breakdown` : ""}
      >
        {selectedAttack && (
          <div className="space-y-4">
            <div className="rounded-xl overflow-hidden border-2 border-[#A66B3D] aspect-[16/9]">
              <EnemyWarBaseCanvas />
            </div>

            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]">
                <p className="text-[#E6CFAF] font-bold">Result (Demo)</p>
                <p className="font-display text-lg text-[#FFD97D]">
                  {selectedAttack.stars}★ • {selectedAttack.destruction}%
                </p>
              </div>
              <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]">
                <p className="text-[#E6CFAF] font-bold">Strategy Used</p>
                <p className="font-extrabold text-white mt-1">{selectedAttack.strategy}</p>
              </div>
              <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]">
                <p className="text-[#E6CFAF] font-bold">AI Alignment</p>
                <p className="font-extrabold text-[#BEF28B] mt-1">
                  {selectedAttack.aiFollowed ? "Followed AI" : "Overrode AI"}
                </p>
              </div>
            </div>

            <div className="coc-parchment p-3.5 space-y-2 text-xs font-bold text-[#352012]">
              <p><span className="font-black text-[#8C4D14]">AI Critique:</span> {selectedAttack.critique}</p>
              <p><span className="font-black text-[#8C4D14]">Lessons Learned:</span> {selectedAttack.lessons}</p>
              <p><span className="font-black text-[#315B35]">Future Improvement:</span> {selectedAttack.futureImprovement}</p>
            </div>

            <div className="flex flex-wrap gap-2 justify-end">
              <Link to="/battle/blueprint" onClick={() => setSelectedAttack(null)}>
                <GameButton variant="stone" size="sm">Open Blueprint</GameButton>
              </Link>
              <Link to="/intelligence/adaptive" onClick={() => setSelectedAttack(null)}>
                <GameButton variant="gold" size="sm">View Adaptive Loop</GameButton>
              </Link>
            </div>
          </div>
        )}
      </GameModal>
    </div>
  );
}
