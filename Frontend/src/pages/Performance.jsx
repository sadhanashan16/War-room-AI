import React, { useState } from "react";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import { BarChart3, Star, Target, Award, TrendingUp } from "lucide-react";
import {
  PERFORMANCE_BY_RANGE,
  STAR_DISTRIBUTION,
  STRATEGY_PERFORMANCE,
  TROOP_EFFECTIVENESS,
} from "../data/mockAttacks";
import { PageHeader, GamePanel, GameBadge } from "../components/game-ui/GameUI";
import { useApp } from "../context/AppContext";

const RANGES = [
  { key: "7d", label: "Last 7 Days" },
  { key: "30d", label: "Last 30 Days" },
  { key: "90d", label: "Last 90 Days" },
  { key: "all", label: "All Time" },
];

export default function Performance() {
  const { backendStatus, livePerformance } = useApp();
  const [range, setRange] = useState("30d");
  const baseData = PERFORMANCE_BY_RANGE[range] || PERFORMANCE_BY_RANGE["30d"];
  const data = livePerformance?.total_attacks > 0
    ? {
        ...baseData,
        threeStarRate: livePerformance.attack_success_rate ?? baseData.threeStarRate,
        avgDestruction: livePerformance.average_destruction_percentage ?? baseData.avgDestruction,
        avgStars: livePerformance.average_stars ?? baseData.avgStars,
        totalAttacks: livePerformance.total_attacks,
      }
    : baseData;

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Player Intelligence" },
          { label: "Performance Dashboard" },
        ]}
        title="Player Performance Dashboard"
        subtitle="Track destruction trends, star distribution, strategy win rates, and troop effectiveness."
        badge={{ label: "Sample Demo Data", tone: "sky" }}
        actions={
          <div className="flex flex-wrap gap-1.5 bg-[#1B3424] p-1 rounded-xl border border-[#497A4A]">
            {RANGES.map((r) => (
              <button
                key={r.key}
                onClick={() => setRange(r.key)}
                className={`px-3 py-1.5 rounded-lg text-xs font-extrabold transition-all ${
                  range === r.key
                    ? "bg-[#F5BD45] text-[#352012]"
                    : "text-[#CBE4B6] hover:text-white"
                }`}
              >
                {r.label}
              </button>
            ))}
          </div>
        }
      />

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">Total Attacks</p>
          <p className="font-display text-2xl text-white mt-1">{data.kpis.totalAttacks}</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">Avg Destruction</p>
          <p className="font-display text-2xl text-[#9BE2FF] mt-1">{data.kpis.avgDestruction}%</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">Avg Stars</p>
          <p className="font-display text-2xl text-[#F5BD45] mt-1 flex items-center gap-1">
            {data.kpis.avgStars} <Star className="w-4 h-4 fill-[#F5BD45]" />
          </p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">3-Star Rate</p>
          <p className="font-display text-2xl text-[#BEF28B] mt-1">{data.kpis.threeStarRate}%</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">Consistency</p>
          <p className="font-display text-2xl text-[#ECC3FF] mt-1">{data.kpis.consistency}%</p>
        </GamePanel>
        <GamePanel variant="wood" className="p-3.5">
          <p className="text-[10px] font-black uppercase text-[#FFD97D]">Top Strategy</p>
          <p className="text-xs font-black text-white mt-1.5 leading-snug">{data.kpis.topStrategy}</p>
        </GamePanel>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Destruction & Baseline Trend */}
        <GamePanel variant="forest" className="lg:col-span-8 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
              <TrendingUp className="w-5 h-5" /> Destruction Percentage Trend
            </h2>
            <GameBadge tone="green">Demo Trend</GameBadge>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.trend}>
                <defs>
                  <linearGradient id="destGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#F5BD45" stopOpacity={0.6} />
                    <stop offset="95%" stopColor="#F5BD45" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#3E6444" />
                <XAxis dataKey="label" stroke="#CBE4B6" fontSize={12} />
                <YAxis domain={[50, 100]} stroke="#CBE4B6" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: "#1B3424", borderColor: "#F5BD45", borderRadius: 12 }} />
                <Area type="monotone" dataKey="destruction" name="Your Destruction %" stroke="#F5BD45" strokeWidth={3} fill="url(#destGrad)" />
                <Area type="monotone" dataKey="baseline" name="Clan Avg %" stroke="#55B9E8" strokeWidth={2} fill="none" strokeDasharray="5 5" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </GamePanel>

        {/* Star Distribution */}
        <GamePanel variant="forest" className="lg:col-span-4 space-y-3">
          <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
            <Award className="w-5 h-5" /> Star Distribution
          </h2>
          <div className="h-52 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={STAR_DISTRIBUTION} dataKey="count" nameKey="name" innerRadius={48} outerRadius={78} paddingAngle={4}>
                  {STAR_DISTRIBUTION.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "#1B3424", borderColor: "#F5BD45", borderRadius: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center gap-4 text-xs font-extrabold">
            {STAR_DISTRIBUTION.map((s) => (
              <span key={s.name} className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: s.color }} />
                {s.name}: {s.count}
              </span>
            ))}
          </div>
        </GamePanel>

        {/* Strategy Performance */}
        <GamePanel variant="forest" className="lg:col-span-6 space-y-3">
          <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
            <BarChart3 className="w-5 h-5" /> Performance by Attack Strategy (%)
          </h2>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={STRATEGY_PERFORMANCE}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3E6444" />
                <XAxis dataKey="strategy" stroke="#CBE4B6" fontSize={11} />
                <YAxis stroke="#CBE4B6" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#1B3424", borderColor: "#F5BD45", borderRadius: 12 }} />
                <Bar dataKey="winRate" name="3-Star Win %" fill="#75A947" radius={[6, 6, 0, 0]} />
                <Bar dataKey="avgDestruction" name="Avg Destruction %" fill="#F5BD45" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GamePanel>

        {/* Troop Effectiveness */}
        <GamePanel variant="forest" className="lg:col-span-6 space-y-3">
          <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
            <Target className="w-5 h-5" /> Troop Effectiveness Score
          </h2>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={TROOP_EFFECTIVENESS} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3E6444" />
                <XAxis type="number" domain={[0, 100]} stroke="#CBE4B6" fontSize={11} />
                <YAxis type="category" dataKey="troop" stroke="#FFF9E8" fontSize={11} width={96} />
                <Tooltip contentStyle={{ backgroundColor: "#1B3424", borderColor: "#F5BD45", borderRadius: 12 }} />
                <Bar dataKey="score" name="Effectiveness" fill="#55B9E8" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GamePanel>
      </div>
    </div>
  );
}
