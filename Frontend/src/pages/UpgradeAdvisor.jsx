import React, { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpCircle, CheckCircle2, CalendarClock, Sparkles } from "lucide-react";
import { useApp } from "../context/AppContext";
import { ResourceIcon } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";
import { warroomApi } from "../services/apiClient";

const PRIORITIES = ["Critical", "High", "Medium", "Low"];

export default function UpgradeAdvisor() {
  const { upgradePriorities, setUpgradePriorities, setScheduleTasks, addToast, backendStatus, refreshBackendData } = useApp();
  const [filterPriority, setFilterPriority] = useState("All");
  const [recomputing, setRecomputing] = useState(false);

  const handleRecalculate = async () => {
    setRecomputing(true);
    try {
      await warroomApi.generateUpgrades(10);
      await warroomApi.planSchedule(6);
      await refreshBackendData();
      addToast("Upgrades Recalculated", "MCDA + DAG priorities refreshed from backend.", "green");
    } catch (err) {
      addToast("Recalculation Failed", err.message, "red");
    } finally {
      setRecomputing(false);
    }
  };

  const changePriority = (id, nextPriority) => {
    setUpgradePriorities((prev) =>
      prev.map((u) => (u.id === id ? { ...u, priority: nextPriority } : u))
    );
    addToast("Priority Updated", `Moved upgrade to ${nextPriority} tier.`, "gold");
  };

  const toggleApproval = (item) => {
    const nextApproved = !item.approved;
    setUpgradePriorities((prev) =>
      prev.map((u) => (u.id === item.id ? { ...u, approved: nextApproved } : u))
    );
    if (nextApproved) {
      setScheduleTasks((prev) => {
        if (prev.some((t) => t.name.startsWith(item.name))) return prev;
        return [
          ...prev,
          {
            id: `sch-${Date.now()}`,
            name: `${item.name} (Lv.${item.currentLevel} → ${item.targetLevel})`,
            slot: item.type === "Laboratory" ? "Laboratory" : item.type === "Hero" ? "Hero Queue" : "Builder #5",
            category: item.type,
            dayStart: 2,
            durationDays: 5,
            cost: Number(String(item.cost).replace(/,/g, "")) || 12000000,
            resource: item.resourceType,
            priority: item.priority,
            warConflict: false,
          },
        ];
      });
      addToast("Approved & Queued", `${item.name} added to Upgrade Schedule Planner.`, "green");
    } else {
      addToast("Approval Removed", `${item.name} marked pending.`, "sky");
    }
  };

  const filtered = upgradePriorities.filter((u) =>
    filterPriority === "All" ? true : u.priority === filterPriority
  );

  const toneForPriority = (p) =>
    p === "Critical" ? "red" : p === "High" ? "gold" : p === "Medium" ? "sky" : "stone";

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Village Management" },
          { label: "Upgrade Priority Advisor" },
        ]}
        title="Upgrade Priority Advisor"
        subtitle="AI-ranked village & lab upgrades tied to your preferred Hydra attacks, past failures, and CWL schedule."
        badge={{
          label: backendStatus === "online" ? "Backend Live • MCDA + DAG" : "Personalized Demo Advisor",
          tone: backendStatus === "online" ? "green" : "gold",
        }}
        actions={
          <div className="flex flex-wrap gap-2">
            {backendStatus === "online" && (
              <GameButton variant="sky" onClick={handleRecalculate} disabled={recomputing}>
                <Sparkles className={`w-4 h-4 ${recomputing ? "animate-spin" : ""}`} />
                {recomputing ? "Recalculating..." : "Recalculate Priorities"}
              </GameButton>
            )}
            <Link to="/village/planner">
              <GameButton variant="green">
                <CalendarClock className="w-4 h-4" /> Open Schedule Planner
              </GameButton>
            </Link>
          </div>
        }
      />

      {/* Recommendation Factors Banner */}
      <GamePanel variant="parchment" className="space-y-2">
        <h2 className="font-display text-lg text-[#352012] flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-[#B77B25]" /> Ranking Factors Used (Consistent With Your Profile)
        </h2>
        <div className="flex flex-wrap gap-2 text-xs font-extrabold text-[#352012]">
          <span className="px-2.5 py-1 rounded-lg bg-white/75 border border-[#C9A86A]">
            Preferred Strategy: Queen Charge Hydra Air
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-white/75 border border-[#C9A86A]">
            Weakness Fix: Hog Rider Lv.11 → Lv.12 (-13% Ground Gap)
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-white/75 border border-[#C9A86A]">
            Upcoming War: Nordic Dragons (5h 42m)
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-white/75 border border-[#C9A86A]">
            Available Dark Elixir: 248,500
          </span>
        </div>
      </GamePanel>

      {/* Priority Filter */}
      <div className="flex flex-wrap gap-2">
        {["All", ...PRIORITIES].map((p) => (
          <button
            key={p}
            onClick={() => setFilterPriority(p)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-extrabold border transition-all ${
              filterPriority === p
                ? "bg-[#F5BD45] text-[#352012] border-[#FFEAA0]"
                : "bg-[#1B3424] text-[#CBE4B6] border-[#497A4A] hover:border-[#F5BD45]"
            }`}
          >
            {p}
          </button>
        ))}
      </div>

      {/* Recommendations List */}
      <div className="space-y-3">
        {filtered.map((item) => (
          <GamePanel key={item.id} variant="forest" className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div className="space-y-1.5 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <GameBadge tone={toneForPriority(item.priority)}>{item.priority}</GameBadge>
                <GameBadge tone="dark">{item.type}</GameBadge>
                <span className="text-xs font-black text-[#BEF28B]">
                  Impact Score: {item.importanceScore}/100
                </span>
              </div>

              <h3 className="font-display text-xl text-[#FFF9E8] flex items-center gap-2">
                <ArrowUpCircle className="w-5 h-5 text-[#F5BD45]" />
                {item.name} (Lv.{item.currentLevel} → Lv.{item.targetLevel})
              </h3>

              <p className="text-xs sm:text-sm font-semibold text-[#D7E8CA]">{item.reason}</p>

              <div className="flex flex-wrap items-center gap-4 pt-1 text-xs font-extrabold">
                <span className="flex items-center gap-1 text-[#FFD97D]">
                  <ResourceIcon type={item.resourceType} className="w-4 h-4" />
                  {item.cost}
                </span>
                <span className="text-[#9BE2FF]">Duration: {item.duration}</span>
                <span className="text-[#ECC3FF]">Status: {item.status}</span>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 shrink-0">
              <select
                value={item.priority}
                onChange={(e) => changePriority(item.id, e.target.value)}
                className="rounded-xl bg-[#15281C] border-2 border-[#497A4A] px-3 py-2 text-xs font-extrabold text-[#FFF9E8]"
              >
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>
                    Priority: {p}
                  </option>
                ))}
              </select>

              <GameButton
                variant={item.approved ? "green" : "gold"}
                size="sm"
                onClick={() => toggleApproval(item)}
              >
                <CheckCircle2 className="w-4 h-4" />
                {item.approved ? "Approved & Queued" : "Approve & Queue"}
              </GameButton>
            </div>
          </GamePanel>
        ))}
      </div>
    </div>
  );
}
