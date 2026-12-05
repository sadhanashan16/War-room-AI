import React from "react";
import { Link } from "react-router-dom";
import {
  Swords,
  Sliders,
  CheckCircle2,
  Plus,
  Minus,
  Sparkles,
  ArrowRight,
  Cpu,
  BarChart3,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { TROOPS, SPELLS, HEROES, SIEGE_MACHINES, ARMY_CAPACITY } from "../data/mockTroops";
import {
  STRATEGIES,
  RULE_ENGINE_CHECKS,
  STATISTICAL_ENGINE_METRICS,
} from "../data/mockStrategies";
import { PageHeader, GamePanel, GameButton, GameBadge, ProgressBar } from "../components/game-ui/GameUI";

const PLAYSTYLES = [
  "Hybrid / Queen Charge Air",
  "Ground Surgical (Hog/Miner)",
  "Power Smash (Yeti/Bowler)",
  "Air Line Sweep",
];

export default function AttackStrategy() {
  const {
    player,
    preferredStyle,
    setPreferredStyle,
    heroLevels,
    setHeroLevels,
    troopLevels,
    activeStrategy,
    selectStrategy,
    customArmy,
    setCustomArmy,
    addToast,
    backendStatus,
    liveStrategy,
    runRealWarRoom,
    busyAction,
  } = useApp();

  const totalHousing = customArmy.reduce((sum, item) => {
    const t = TROOPS.find((tr) => tr.id === item.troopId);
    return sum + (t ? t.housingSpace * item.qty : 0);
  }, 0);

  const updateTroopQty = (troopId, delta) => {
    setCustomArmy((prev) =>
      prev.map((item) =>
        item.troopId === troopId ? { ...item, qty: Math.max(0, item.qty + delta) } : item
      )
    );
  };

  const resetArmy = () => {
    setCustomArmy(activeStrategy.army);
    addToast("Army Reset", "Restored AI-recommended troop counts.", "sky");
  };

  const selectedSiege = SIEGE_MACHINES.find((s) => s.id === activeStrategy.siegeId) || SIEGE_MACHINES[0];

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Battle Command" },
          { label: "Personalized Attack Strategy" },
        ]}
        title="Personalized Attack Strategy"
        subtitle="Tailored to your exact Town Hall, troop & hero levels, preferred playstyle, and historical attack outcomes."
        badge={{ label: "Major USP • Demo Engine", tone: "gold" }}
        actions={
          <>
            <Link to="/battle/blueprint">
              <GameButton variant="green">
                View Annotated Blueprint <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
            <Link to="/war-room/explainable">
              <GameButton variant="stone">Why This Pick?</GameButton>
            </Link>
          </>
        }
      />

      {/* Strategy Selector Pills */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {STRATEGIES.map((st) => {
          const isSelected = st.id === activeStrategy.id;
          return (
            <button
              key={st.id}
              onClick={() => selectStrategy(st.id)}
              className={`text-left p-4 rounded-2xl border-2 transition-all ${
                isSelected
                  ? "coc-wood-panel border-[#F5BD45] scale-[1.01]"
                  : "coc-forest-panel hover:border-[#9BE2FF]"
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1.5">
                <GameBadge tone={isSelected ? "gold" : "stone"}>{st.tag}</GameBadge>
                <span className="text-sm font-black text-[#BEF28B]">{st.threeStarProb}% 3-Star</span>
              </div>
              <p className="font-display text-lg text-[#FFF9E8]">{st.name}</p>
              <p className="text-xs font-bold text-[#D7E8CA] mt-1">
                {st.style} • Avg Destruction: {st.avgDestruction}% (Demo)
              </p>
            </button>
          );
        })}
      </div>

      {/* Main Split: Player Profile Inputs vs Recommended Army & Plan */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        {/* Left: Interactive Player Inputs */}
        <GamePanel variant="forest" className="xl:col-span-4 space-y-4">
          <div className="flex items-center justify-between border-b border-[#497A4A] pb-2.5">
            <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
              <Sliders className="w-4 h-4" /> Player Profile Inputs
            </h2>
            <GameBadge tone="gold">TH {player.townHall}</GameBadge>
          </div>

          <div className="space-y-1.5">
            <label className="text-xs font-black uppercase tracking-wider text-[#BFE898]">
              Preferred Attack Style
            </label>
            <select
              value={preferredStyle}
              onChange={(e) => {
                setPreferredStyle(e.target.value);
                addToast("Preference Updated", `Style tuned to ${e.target.value}`, "sky");
              }}
              className="w-full rounded-xl bg-[#15281C] border-2 border-[#497A4A] px-3 py-2 text-sm font-bold text-[#FFF9E8] focus:outline-none focus:border-[#F5BD45]"
            >
              {PLAYSTYLES.map((style) => (
                <option key={style} value={style}>
                  {style}
                </option>
              ))}
            </select>
          </div>

          {/* Interactive Hero Sliders */}
          <div className="space-y-3 pt-1">
            <p className="text-xs font-black uppercase tracking-wider text-[#BFE898]">
              Hero Levels (Interactive)
            </p>
            {HEROES.map((hero) => {
              const lvl = heroLevels[hero.id] ?? hero.level;
              return (
                <div key={hero.id} className="space-y-1">
                  <div className="flex items-center justify-between text-xs font-bold">
                    <span className="text-[#FFF9E8]">{hero.name}</span>
                    <span className="text-[#FFD97D] font-black">Lv. {lvl} / {hero.maxLevel}</span>
                  </div>
                  <input
                    type="range"
                    min={Math.max(1, hero.maxLevel - 20)}
                    max={hero.maxLevel}
                    value={lvl}
                    onChange={(e) =>
                      setHeroLevels((prev) => ({ ...prev, [hero.id]: Number(e.target.value) }))
                    }
                    className="w-full accent-[#F5BD45] cursor-pointer"
                  />
                </div>
              );
            })}
          </div>

          {/* Key Troop Readiness */}
          <div className="space-y-2 pt-2 border-t border-[#497A4A]/70">
            <p className="text-xs font-black uppercase tracking-wider text-[#BFE898]">
              Key Troop Levels & Weakness Flags
            </p>
            <div className="grid grid-cols-2 gap-2 text-xs">
              {["dragon", "dragon_rider", "hog_rider", "electro_dragon"].map((tid) => {
                const tr = TROOPS.find((t) => t.id === tid);
                const lvl = troopLevels[tid] ?? tr.level;
                const maxed = lvl >= tr.maxLevel;
                return (
                  <div key={tid} className="p-2 rounded-xl bg-[#15281C] border border-[#3E6444]">
                    <p className="font-extrabold text-[#FFF9E8] truncate">{tr.name}</p>
                    <p className={`font-black ${maxed ? "text-[#9FE062]" : "text-[#F5BD45]"}`}>
                      Lv.{lvl}/{tr.maxLevel} {maxed ? "• Max" : "• Under"}
                    </p>
                  </div>
                );
              })}
            </div>
            <div className="p-2.5 rounded-xl bg-[#D84B42]/20 border border-[#D84B42]/60 text-xs font-bold text-[#FFE3E1]">
              Historical Weakness: Early Freeze usage & rushed funnel under 20s.
            </div>
          </div>
        </GamePanel>

        {/* Right: Recommended Army Composition & Approach */}
        <div className="xl:col-span-8 space-y-5">
          <GamePanel variant="wood" className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
                  <Swords className="w-5 h-5" /> Recommended Army Composition
                </h2>
                <p className="text-xs font-bold text-[#E6CFAF]">
                  Adjust troop quantities below to test housing space fit
                </p>
              </div>
              <div className="flex items-center gap-2">
                <GameBadge tone={totalHousing > ARMY_CAPACITY.troopsMax ? "red" : "green"}>
                  Capacity: {totalHousing} / {ARMY_CAPACITY.troopsMax}
                </GameBadge>
                <GameButton variant="stone" size="sm" onClick={resetArmy}>
                  Reset Army
                </GameButton>
              </div>
            </div>

            <ProgressBar
              value={totalHousing}
              max={ARMY_CAPACITY.troopsMax}
              tone={totalHousing > ARMY_CAPACITY.troopsMax ? "red" : "gold"}
              height="h-2.5"
            />

            {/* Troop Cards with +/- */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5">
              {customArmy.map((entry) => {
                const tr = TROOPS.find((t) => t.id === entry.troopId);
                if (!tr) return null;
                return (
                  <div
                    key={tr.id}
                    className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]/70 flex items-center justify-between gap-2"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div
                        className="w-9 h-9 rounded-lg flex items-center justify-center text-[10px] font-black text-white border border-white/30 shrink-0"
                        style={{ backgroundColor: tr.color }}
                      >
                        {tr.short}
                      </div>
                      <div className="min-w-0">
                        <p className="text-xs font-extrabold text-[#FFF9E8] truncate">{tr.name}</p>
                        <p className="text-[10px] font-bold text-[#FFD97D]">
                          Lv.{troopLevels[tr.id] ?? tr.level} • {tr.housingSpace} space
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 shrink-0">
                      <button
                        onClick={() => updateTroopQty(tr.id, -1)}
                        className="w-6 h-6 rounded bg-[#2D190D] hover:bg-[#D84B42] text-white flex items-center justify-center"
                      >
                        <Minus className="w-3 h-3" />
                      </button>
                      <span className="w-6 text-center text-sm font-black text-[#FFF9E8]">
                        {entry.qty}
                      </span>
                      <button
                        onClick={() => updateTroopQty(tr.id, 1)}
                        className="w-6 h-6 rounded bg-[#2D190D] hover:bg-[#75A947] text-white flex items-center justify-center"
                      >
                        <Plus className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Spells & Siege Machine */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
              <div className="p-3 rounded-xl bg-[#3D2314] border border-[#B65BDF]/60 space-y-2">
                <p className="text-xs font-black uppercase tracking-wider text-[#ECC3FF]">
                  Spell Composition ({activeStrategy.spellsUsed}/{ARMY_CAPACITY.spellsMax} Space)
                </p>
                <div className="flex flex-wrap gap-2">
                  {activeStrategy.spells.map((sp) => {
                    const spellObj = SPELLS.find((s) => s.id === sp.spellId);
                    if (!spellObj) return null;
                    return (
                      <span
                        key={sp.spellId}
                        className="px-2.5 py-1 rounded-lg text-xs font-extrabold text-white border border-white/25"
                        style={{ backgroundColor: spellObj.color }}
                      >
                        {sp.qty}x {spellObj.name} (Lv.{spellObj.level})
                      </span>
                    );
                  })}
                </div>
              </div>

              <div className="p-3 rounded-xl bg-[#3D2314] border border-[#F5BD45]/60 space-y-1">
                <p className="text-xs font-black uppercase tracking-wider text-[#FFD97D]">
                  Siege Machine & Clan Castle
                </p>
                <p className="text-sm font-extrabold text-[#FFF9E8]">
                  {selectedSiege.name} (Lv.{selectedSiege.level})
                </p>
                <p className="text-xs font-semibold text-[#E6CFAF]">
                  CC Fill: {selectedSiege.ccTroops}
                </p>
              </div>
            </div>
          </GamePanel>

          {/* Attack Approach + Personalization Explanation */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <GamePanel variant="parchment" className="space-y-2.5">
              <h3 className="font-display text-lg text-[#352012]">Attack Approach</h3>
              <div className="space-y-2 text-xs font-bold text-[#352012]">
                <p><span className="font-black text-[#8C4D14]">Direction:</span> {activeStrategy.approach.direction}</p>
                <p><span className="font-black text-[#8C4D14]">Funnel:</span> {activeStrategy.approach.funnel}</p>
                <p><span className="font-black text-[#8C4D14]">Main Push:</span> {activeStrategy.approach.mainDeployment}</p>
                <p><span className="font-black text-[#8C4D14]">Heroes:</span> {activeStrategy.approach.heroDeployment}</p>
                <p><span className="font-black text-[#8C4D14]">Spells:</span> {activeStrategy.approach.spellTiming}</p>
                <p><span className="font-black text-[#8C4D14]">Cleanup:</span> {activeStrategy.approach.cleanup}</p>
              </div>
            </GamePanel>

            <GamePanel variant="forest" className="space-y-2.5">
              <h3 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
                <Sparkles className="w-4 h-4" /> Why Personalized For You
              </h3>
              <ul className="space-y-2">
                {activeStrategy.personalizationReason.map((r, i) => (
                  <li key={i} className="flex items-start gap-2 text-xs font-semibold text-[#E6F2D9]">
                    <CheckCircle2 className="w-4 h-4 text-[#9FE062] shrink-0 mt-0.5" />
                    <span>{r}</span>
                  </li>
                ))}
              </ul>
            </GamePanel>
          </div>
        </div>
      </div>

      {/* Rules + Statistical Engine Visualization */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <GamePanel variant="forest" className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-lg text-[#9BE2FF] flex items-center gap-2">
              <Cpu className="w-5 h-5" /> Rule-Based Engine Checks
            </h2>
            <GameBadge tone="sky">Hard Constraints</GameBadge>
          </div>
          <div className="space-y-2">
            {RULE_ENGINE_CHECKS.map((chk, idx) => (
              <div key={idx} className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-start justify-between gap-3">
                <div>
                  <p className="text-xs font-extrabold text-[#FFF9E8]">{chk.rule}</p>
                  <p className="text-[11px] font-semibold text-[#CBE4B6] mt-0.5">{chk.detail}</p>
                </div>
                <GameBadge tone="green">{chk.status}</GameBadge>
              </div>
            ))}
          </div>
        </GamePanel>

        <GamePanel variant="forest" className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
              <BarChart3 className="w-5 h-5" /> Statistical Engine Comparison
            </h2>
            <GameBadge tone="gold">Representative Demo Values</GameBadge>
          </div>
          <div className="space-y-2.5">
            {STATISTICAL_ENGINE_METRICS.map((row) => (
              <div key={row.strategy} className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] space-y-1.5">
                <div className="flex items-center justify-between text-xs font-extrabold">
                  <span className="text-[#FFF9E8]">{row.strategy}</span>
                  <span className="text-[#FFD97D]">
                    {row.winRate}% Win • {row.avgDestruction}% Avg • {row.avgStars}★
                  </span>
                </div>
                <ProgressBar value={row.winRate} max={100} tone={row.winRate > 80 ? "green" : row.winRate > 65 ? "gold" : "red"} height="h-2" />
                <p className="text-[10px] font-bold text-[#B3D69A]">Historical Fit: {row.sampleMatch}</p>
              </div>
            ))}
          </div>
        </GamePanel>
      </div>
    </div>
  );
}
