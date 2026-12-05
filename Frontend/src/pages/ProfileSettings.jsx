import React from "react";
import { UserCircle, Settings as SettingsIcon, RotateCcw, Shield, Sparkles } from "lucide-react";
import { useApp } from "../context/AppContext";
import { HEROES, TROOPS } from "../data/mockTroops";
import { TownHallIllustration } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

export function PlayerProfile() {
  const { player, setPlayer, heroLevels, troopLevels, addToast } = useApp();

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[{ label: "Kingdom", to: "/" }, { label: "Player Profile" }]}
        title="Chief Profile & Army Roster"
        subtitle="Centralized player identity and troop/hero levels synchronized across Strategy, Upgrades, and Analytics."
        badge={{ label: player.tag, tone: "gold" }}
      />

      <GamePanel variant="wood" className="flex flex-col md:flex-row items-center gap-6">
        <div className="p-2 rounded-2xl bg-[#274A33] border-2 border-[#B77B25]">
          <TownHallIllustration level={player.townHall} className="w-28 h-28" />
        </div>
        <div className="flex-1 space-y-2 text-center md:text-left">
          <div className="flex flex-wrap items-center justify-center md:justify-start gap-2">
            <GameBadge tone="gold">{player.league}</GameBadge>
            <GameBadge tone="green">{player.clanName} (Lv.{player.clanLevel})</GameBadge>
          </div>
          <h2 className="font-display text-3xl text-white">{player.name}</h2>
          <p className="text-sm font-bold text-[#E6CFAF]">
            War Stars: {player.warStars} • Attack Wins: {player.attackWins} • Trophies: {player.trophies}
          </p>
          <div className="pt-1 flex flex-wrap justify-center md:justify-start gap-2 items-center">
            <label className="text-xs font-black text-[#FFD97D]">Chief Display Name:</label>
            <input
              value={player.name}
              onChange={(e) => setPlayer((p) => ({ ...p, name: e.target.value }))}
              className="rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-1 text-xs font-extrabold text-white"
            />
            <GameButton
              variant="gold"
              size="sm"
              onClick={() => addToast("Profile Saved", "Updated Chief display name.", "green")}
            >
              Save
            </GameButton>
          </div>
        </div>
      </GamePanel>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <GamePanel variant="forest" className="space-y-3">
          <h3 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <Shield className="w-5 h-5" /> Hero Roster
          </h3>
          <div className="space-y-2.5">
            {HEROES.map((h) => (
              <div key={h.id} className="p-3 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-center justify-between">
                <div>
                  <p className="text-sm font-extrabold text-white">{h.name}</p>
                  <p className="text-xs font-semibold text-[#CBE4B6]">{h.equipment}</p>
                </div>
                <GameBadge tone="gold">Lv. {heroLevels[h.id] ?? h.level} / {h.maxLevel}</GameBadge>
              </div>
            ))}
          </div>
        </GamePanel>

        <GamePanel variant="forest" className="space-y-3">
          <h3 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <UserCircle className="w-5 h-5" /> Key Troop Levels
          </h3>
          <div className="grid grid-cols-2 gap-2.5">
            {TROOPS.slice(0, 10).map((t) => (
              <div key={t.id} className="p-2.5 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-center justify-between text-xs">
                <span className="font-extrabold text-white truncate">{t.name}</span>
                <span className="font-black text-[#BEF28B] shrink-0">
                  Lv.{troopLevels[t.id] ?? t.level}/{t.maxLevel}
                </span>
              </div>
            ))}
          </div>
        </GamePanel>
      </div>
    </div>
  );
}

export function SettingsPage() {
  const { settings, setSettings, resetDemoStorage, addToast } = useApp();

  const toggleSetting = (key, label) => {
    setSettings((prev) => ({ ...prev, [key]: !prev[key] }));
    addToast("Setting Updated", `${label} toggled.`, "sky");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[{ label: "Kingdom", to: "/" }, { label: "Settings" }]}
        title="War Room Settings"
        subtitle="Customize demo preferences, companion behavior, and local prototype persistence."
        badge={{ label: "Frontend Prototype", tone: "stone" }}
      />

      <GamePanel variant="forest" className="space-y-4 max-w-2xl">
        <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
          <SettingsIcon className="w-5 h-5" /> Interface & Demo Preferences
        </h2>

        {[
          { key: "animations", label: "Enable Framer Motion Battle Animations", desc: "Smooth transitions, scanning beams, and agent pulses." },
          { key: "autoOpenCompanion", label: "Quick Companion Sync", desc: "Sync active blueprint marker clicks with Battle Companion step." },
          { key: "demoWatermarks", label: "Show Demo Output Badges", desc: "Clearly distinguish simulated AI outputs from live gameplay." },
        ].map((item) => (
          <div key={item.key} className="p-3.5 rounded-xl bg-[#15281C] border border-[#3E6444] flex items-center justify-between gap-4">
            <div>
              <p className="text-sm font-extrabold text-white">{item.label}</p>
              <p className="text-xs font-semibold text-[#CBE4B6]">{item.desc}</p>
            </div>
            <GameButton
              variant={settings[item.key] ? "green" : "stone"}
              size="sm"
              onClick={() => toggleSetting(item.key, item.label)}
            >
              {settings[item.key] ? "Enabled" : "Disabled"}
            </GameButton>
          </div>
        ))}

        <div className="pt-3 border-t border-[#3E6444] flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs font-semibold text-[#D7E8CA] flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-[#F5BD45]" />
            Reset all localStorage demo edits back to initial hackathon state.
          </div>
          <GameButton variant="red" size="sm" onClick={resetDemoStorage}>
            <RotateCcw className="w-4 h-4" /> Reset Demo State
          </GameButton>
        </div>
      </GamePanel>
    </div>
  );
}
