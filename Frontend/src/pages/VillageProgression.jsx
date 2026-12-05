import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Castle, CheckCircle2, Clock, Hammer, ArrowRight } from "lucide-react";
import { useApp } from "../context/AppContext";
import { VILLAGE_CATEGORIES, VILLAGE_BUILDINGS } from "../data/mockVillage";
import { TROOPS, HEROES } from "../data/mockTroops";
import { ResourceIcon } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge, ProgressBar } from "../components/game-ui/GameUI";

export default function VillageProgression() {
  const { player, troopLevels, heroLevels, backendStatus, liveVillage } = useApp();
  const [category, setCategory] = useState("All");
  const [statusFilter, setStatusFilter] = useState("all");

  const villageItems =
    backendStatus === "online" && liveVillage?.buildings?.length
      ? [
          ...liveVillage.buildings.map((b) => ({
            id: `b-${b.id}`,
            name: b.name,
            category: b.category || "Defense",
            level: b.level,
            maxLevel: b.max_level || b.level + 1,
            status: b.is_upgrading ? "upgrading" : b.max_level && b.level >= b.max_level ? "maxed" : "ready",
          })),
          ...(liveVillage.heroes || []).map((h) => ({
            id: `h-${h.id}`,
            name: h.name,
            category: "Heroes",
            level: h.level,
            maxLevel: h.max_level || 95,
            status: h.is_upgrading ? "upgrading" : "ready",
          })),
        ]
      : VILLAGE_BUILDINGS;

  const filtered = villageItems.filter((b) => {
    if (category !== "All" && b.category !== category) return false;
    if (statusFilter !== "all" && b.status !== statusFilter) return false;
    return true;
  });

  const avgHeroPct = Math.round(
    (HEROES.reduce((acc, h) => acc + (heroLevels[h.id] ?? h.level) / h.maxLevel, 0) / HEROES.length) * 100
  );
  const avgTroopPct = Math.round(
    (TROOPS.reduce((acc, t) => acc + (troopLevels[t.id] ?? t.level) / t.maxLevel, 0) / TROOPS.length) * 100
  );

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Village Management" },
          { label: "Village Progression" },
        ]}
        title="Village Progression Tracker"
        subtitle={`Monitor Town Hall ${player.townHall} defenses, heroes, troops, laboratory, and resource storage readiness.`}
        badge={{ label: `TH ${player.townHall} • 78% Overall`, tone: "gold" }}
        actions={
          <Link to="/village/advisor">
            <GameButton variant="gold">
              Upgrade Advisor <ArrowRight className="w-4 h-4" />
            </GameButton>
          </Link>
        }
      />

      {/* High-Level Progression Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Defense Progression</p>
          <p className="font-display text-2xl text-white">74%</p>
          <ProgressBar value={74} max={100} tone="red" height="h-2.5" />
        </GamePanel>
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Troop Progression</p>
          <p className="font-display text-2xl text-[#9BE2FF]">{avgTroopPct}%</p>
          <ProgressBar value={avgTroopPct} max={100} tone="sky" height="h-2.5" />
        </GamePanel>
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Hero Progression</p>
          <p className="font-display text-2xl text-[#BEF28B]">{avgHeroPct}%</p>
          <ProgressBar value={avgHeroPct} max={100} tone="green" height="h-2.5" />
        </GamePanel>
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Laboratory</p>
          <p className="font-display text-xl text-[#ECC3FF]">Freeze → Lv.7</p>
          <ProgressBar value={72} max={100} tone="elixir" height="h-2.5" />
        </GamePanel>
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Storages</p>
          <p className="font-display text-2xl text-[#FFD97D]">100% Maxed</p>
          <ProgressBar value={100} max={100} tone="gold" height="h-2.5" />
        </GamePanel>
      </div>

      {/* Category & Status Filters */}
      <GamePanel variant="forest" className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div className="flex flex-wrap gap-1.5">
          {["All", ...VILLAGE_CATEGORIES].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-3 py-1.5 rounded-xl text-xs font-extrabold transition-all ${
                category === cat
                  ? "bg-[#F5BD45] text-[#352012]"
                  : "bg-[#15281C] text-[#CBE4B6] hover:text-white border border-[#3E6444]"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap gap-1.5">
          {[
            { key: "all", label: "All Status" },
            { key: "completed", label: "Completed" },
            { key: "ongoing", label: "Ongoing" },
            { key: "planned", label: "Planned" },
          ].map((st) => (
            <button
              key={st.key}
              onClick={() => setStatusFilter(st.key)}
              className={`px-3 py-1.5 rounded-xl text-xs font-extrabold transition-all ${
                statusFilter === st.key
                  ? "bg-[#75A947] text-white"
                  : "bg-[#15281C] text-[#CBE4B6] border border-[#3E6444]"
              }`}
            >
              {st.label}
            </button>
          ))}
        </div>
      </GamePanel>

      {/* Building Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((b) => {
          const badgeTone =
            b.status === "completed" ? "green" : b.status === "ongoing" ? "gold" : "sky";
          return (
            <GamePanel key={b.id} variant="forest" className="space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="text-[10px] font-black uppercase tracking-wider text-[#9BE2FF]">
                    {b.category}
                  </span>
                  <h3 className="font-display text-lg text-[#FFF9E8] flex items-center gap-1.5">
                    <Castle className="w-4 h-4 text-[#F5BD45]" /> {b.name}
                  </h3>
                </div>
                <GameBadge tone={badgeTone}>{b.status}</GameBadge>
              </div>

              <ProgressBar value={b.currentLevel} max={b.maxLevel} tone={b.status === "completed" ? "green" : "gold"} showLabel />

              <div className="pt-2 border-t border-[#3E6444] flex items-center justify-between text-xs font-bold">
                <span className="flex items-center gap-1 text-[#FFD97D]">
                  <ResourceIcon type={b.resource} className="w-4 h-4" />
                  {b.cost}
                </span>
                <span className="flex items-center gap-1 text-[#CBE4B6]">
                  {b.status === "completed" ? (
                    <CheckCircle2 className="w-3.5 h-3.5 text-[#9FE062]" />
                  ) : b.status === "ongoing" ? (
                    <Hammer className="w-3.5 h-3.5 text-[#F5BD45]" />
                  ) : (
                    <Clock className="w-3.5 h-3.5 text-[#55B9E8]" />
                  )}
                  {b.duration}
                </span>
              </div>
            </GamePanel>
          );
        })}
      </div>
    </div>
  );
}
