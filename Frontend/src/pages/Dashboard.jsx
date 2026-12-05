import React from "react";
import { Link } from "react-router-dom";
import {
  Swords,
  Radar,
  Shield,
  TrendingUp,
  Hammer,
  Sparkles,
  ArrowRight,
  Star,
  Clock,
  CheckCircle2,
  Cpu,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { RECENT_ACTIVITY } from "../data/mockVillage";
import { TownHallIllustration } from "../components/game-ui/ClashIcons";
import { GamePanel, GameButton, GameBadge, ProgressBar } from "../components/game-ui/GameUI";

export default function Dashboard() {
  const { player, activeStrategy, setCompanionOpen, backendStatus, wsStatus, liveDashboard, liveStrategy } = useApp();
  const displayStratName = liveStrategy?.name || activeStrategy.name;

  return (
    <div className="space-y-6">
      {/* Main Welcome Hero */}
      <GamePanel variant="wood" className="relative overflow-hidden">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex flex-col sm:flex-row items-center sm:items-start gap-5 text-center sm:text-left">
            <div className="shrink-0 p-2 rounded-2xl bg-[#274A33]/80 border-2 border-[#B77B25] shadow-lg">
              <TownHallIllustration level={player.townHall} className="w-28 h-28" />
            </div>
            <div className="space-y-2 max-w-xl">
              <div className="flex flex-wrap items-center justify-center sm:justify-start gap-2">
                <GameBadge tone="gold">{player.league} • {player.trophies} Trophies</GameBadge>
                <GameBadge tone={backendStatus === "online" ? "green" : "sky"}>
                  {backendStatus === "online" ? `Live Backend • WS ${wsStatus}` : "Offline Demo Command Center"}
                </GameBadge>
              </div>
              <h1 className="font-display text-3xl sm:text-4xl text-[#FFF9E8] coc-text-shadow">
                Welcome back, Chief!
              </h1>
              <p className="text-sm sm:text-base font-semibold text-[#F7EED7] leading-relaxed">
                War Room agents analyzed <span className="text-[#FFD97D] font-extrabold">{player.upcomingWar.assignedTarget}</span>.
                Active plan: <span className="text-[#9BE2FF] font-extrabold">{displayStratName}</span>{" "}
                {liveDashboard?.performance_summary?.total_attacks > 0
                  ? `(${liveDashboard.performance_summary.attack_success_rate}% recorded win rate across ${liveDashboard.performance_summary.total_attacks} attacks).`
                  : `(heuristic demo estimate — no battles recorded yet).`}
              </p>
              <div className="pt-2 flex flex-wrap items-center justify-center sm:justify-start gap-3">
                <Link to="/war-room/agents">
                  <GameButton variant="gold" size="lg">
                    <Cpu className="w-4 h-4" /> Enter War Room
                  </GameButton>
                </Link>
                <Link to="/battle/base-analysis">
                  <GameButton variant="green" size="lg">
                    <Radar className="w-4 h-4" /> Analyze Enemy Base
                  </GameButton>
                </Link>
                <GameButton
                  variant="stone"
                  size="md"
                  onClick={() => setCompanionOpen(true)}
                >
                  Open Companion
                </GameButton>
              </div>
            </div>
          </div>
        </div>
      </GamePanel>

      {/* Four Essential Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <Link to="/intelligence/history" className="group">
          <GamePanel variant="forest" className="h-full hover:border-[#F5BD45] transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-black uppercase tracking-wider text-[#BFE898]">
                Latest Attack Performance
              </span>
              <Star className="w-4 h-4 text-[#F5BD45] fill-[#F5BD45]" />
            </div>
            <p className="font-display text-2xl text-[#FFF9E8] group-hover:text-[#FFD97D] transition-colors">
              3 Stars • 100%
            </p>
            <p className="text-xs font-bold text-[#D7E8CA] mt-1">
              Iron Bastion #2 • QC Hydra + Clone
            </p>
            <div className="mt-3 flex items-center text-xs font-extrabold text-[#F5BD45] gap-1">
              View History <ArrowRight className="w-3.5 h-3.5" />
            </div>
          </GamePanel>
        </Link>

        <Link to="/battle/strategy" className="group">
          <GamePanel variant="forest" className="h-full hover:border-[#F5BD45] transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-black uppercase tracking-wider text-[#9BE2FF]">
                Active AI Strategy
              </span>
              <Swords className="w-4 h-4 text-[#55B9E8]" />
            </div>
            <p className="font-display text-xl text-[#FFF9E8] group-hover:text-[#FFD97D] transition-colors leading-tight">
              {activeStrategy.name}
            </p>
            <p className="text-xs font-bold text-[#D7E8CA] mt-1.5">
              {activeStrategy.threeStarProb}% Projected 3-Star • {activeStrategy.housingUsed}/300 Space
            </p>
            <div className="mt-3 flex items-center text-xs font-extrabold text-[#9BE2FF] gap-1">
              Inspect Strategy <ArrowRight className="w-3.5 h-3.5" />
            </div>
          </GamePanel>
        </Link>

        <Link to="/village/progression" className="group">
          <GamePanel variant="forest" className="h-full hover:border-[#F5BD45] transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-black uppercase tracking-wider text-[#ECC3FF]">
                Village Progress
              </span>
              <Hammer className="w-4 h-4 text-[#B65BDF]" />
            </div>
            <p className="font-display text-2xl text-[#FFF9E8] group-hover:text-[#FFD97D] transition-colors">
              78% TH15 Maxed
            </p>
            <div className="mt-2">
              <ProgressBar value={78} max={100} tone="elixir" height="h-2.5" />
            </div>
            <p className="text-xs font-bold text-[#D7E8CA] mt-2">
              {player.builders.active}/{player.builders.total} Builders Busy • Lab Active
            </p>
          </GamePanel>
        </Link>

        <Link to="/battle/blueprint" className="group">
          <GamePanel variant="forest" className="h-full hover:border-[#F5BD45] transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-black uppercase tracking-wider text-[#FFB4AF]">
                Upcoming War
              </span>
              <Shield className="w-4 h-4 text-[#D84B42]" />
            </div>
            <p className="font-display text-xl text-[#FFF9E8] group-hover:text-[#FFD97D] transition-colors leading-tight">
              vs {player.upcomingWar.opponent}
            </p>
            <p className="text-xs font-bold text-[#D7E8CA] mt-1.5">
              {player.upcomingWar.status} • Starts in {player.upcomingWar.startsIn}
            </p>
            <div className="mt-3 flex items-center text-xs font-extrabold text-[#FFD97D] gap-1">
              Open Blueprint <ArrowRight className="w-3.5 h-3.5" />
            </div>
          </GamePanel>
        </Link>
      </div>

      {/* Bottom 2-Column Compact Briefing + Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* AI Strategic Briefing */}
        <GamePanel variant="parchment" className="lg:col-span-7 space-y-4">
          <div className="flex items-center justify-between gap-2 border-b-2 border-[#D7C08E] pb-2.5">
            <h2 className="font-display text-xl text-[#352012] flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-[#B77B25]" /> AI Strategic Briefing
            </h2>
            <span className="text-[11px] font-black uppercase px-2.5 py-0.5 rounded-full bg-[#70452B] text-[#FFD97D]">
              3 Key Priorities
            </span>
          </div>

          <div className="space-y-3">
            <div className="p-3 rounded-xl bg-white/65 border border-[#C9A86A] flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <p className="text-[11px] font-black uppercase tracking-wider text-[#9A3412]">
                  Attack Recommendation
                </p>
                <p className="text-sm font-extrabold text-[#352012]">
                  Open at 9:30 with Queen Charge after a 4s Baby Dragon funnel at 7:30; reserve Warden Tome for Battle Blimp.
                </p>
              </div>
              <Link to="/war-room/explainable" className="shrink-0">
                <GameButton variant="gold" size="sm">Why?</GameButton>
              </Link>
            </div>

            <div className="p-3 rounded-xl bg-white/65 border border-[#C9A86A] flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <p className="text-[11px] font-black uppercase tracking-wider text-[#57234F]">
                  Upgrade Recommendation
                </p>
                <p className="text-sm font-extrabold text-[#352012]">
                  Assign Builder #5 to Army Camp Lv.12 (+20 capacity) and queue Hog Rider Lv.12 after Freeze Spell finishes.
                </p>
              </div>
              <Link to="/village/advisor" className="shrink-0">
                <GameButton variant="wood" size="sm">Advisor</GameButton>
              </Link>
            </div>

            <div className="p-3 rounded-xl bg-white/65 border border-[#C9A86A] flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <p className="text-[11px] font-black uppercase tracking-wider text-[#315B35]">
                  Performance Insight
                </p>
                <p className="text-sm font-extrabold text-[#352012]">
                  Your 3-star rate jumps +22% when funneling lasts 25+ seconds before deploying Dragons (Demo Trend).
                </p>
              </div>
              <Link to="/intelligence/behavior" className="shrink-0">
                <GameButton variant="green" size="sm">Insights</GameButton>
              </Link>
            </div>
          </div>
        </GamePanel>

        {/* Recent Activity Timeline */}
        <GamePanel variant="forest" className="lg:col-span-5 space-y-4">
          <div className="flex items-center justify-between border-b border-[#497A4A] pb-2.5">
            <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
              <Clock className="w-5 h-5" /> Recent Activity
            </h2>
            <Link to="/intelligence/performance" className="text-xs font-extrabold text-[#9BE2FF] hover:underline">
              Full Analytics
            </Link>
          </div>

          <div className="space-y-3">
            {RECENT_ACTIVITY.map((item) => (
              <Link
                key={item.id}
                to={item.link}
                className="flex items-start gap-3 p-2.5 rounded-xl bg-[#1A3323]/80 border border-[#3B6242] hover:border-[#F5BD45] transition-colors"
              >
                <div className="mt-0.5 p-1.5 rounded-lg bg-[#315B35] text-[#FFD97D]">
                  {item.category === "attack" && <Swords className="w-4 h-4" />}
                  {item.category === "strategy" && <TrendingUp className="w-4 h-4" />}
                  {item.category === "upgrade" && <CheckCircle2 className="w-4 h-4" />}
                  {item.category === "war" && <Shield className="w-4 h-4" />}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-xs sm:text-sm font-extrabold text-[#FFF9E8] truncate">
                      {item.title}
                    </p>
                    <span className="text-[10px] font-bold text-[#B3D69A] shrink-0">
                      {item.time}
                    </span>
                  </div>
                  <p className="text-xs font-semibold text-[#CBE4B6] mt-0.5">
                    {item.detail}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        </GamePanel>
      </div>
    </div>
  );
}
