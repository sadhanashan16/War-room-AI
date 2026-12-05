import React, { useState } from "react";
import {
  CalendarClock,
  Hammer,
  AlertTriangle,
  Plus,
  ArrowUp,
  ArrowDown,
  Trash2,
  ShieldAlert,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { BUILDER_SLOTS, UPCOMING_WAR_DATES } from "../data/mockUpgrades";
import { ResourceIcon } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge, ProgressBar, GameModal } from "../components/game-ui/GameUI";

export default function UpgradePlanner() {
  const { player, scheduleTasks, setScheduleTasks, addToast } = useApp();
  const [modalOpen, setModalOpen] = useState(false);
  const [newTask, setNewTask] = useState({
    name: "Scattershot #1 (Lv.3 → 4)",
    slot: "Builder #5",
    category: "Defense",
    dayStart: 2,
    durationDays: 6,
    cost: 17500000,
    resource: "gold",
    priority: "High",
  });

  const moveTask = (idx, dir) => {
    const target = idx + dir;
    if (target < 0 || target >= scheduleTasks.length) return;
    const copy = [...scheduleTasks];
    const [removed] = copy.splice(idx, 1);
    copy.splice(target, 0, removed);
    setScheduleTasks(copy);
    addToast("Schedule Reordered", `${removed.name} moved in priority queue.`, "sky");
  };

  const shiftStartDay = (id, delta) => {
    setScheduleTasks((prev) =>
      prev.map((t) => {
        if (t.id !== id) return t;
        const nextDay = Math.min(12, Math.max(1, t.dayStart + delta));
        const hitsWar = t.category === "Heroes" && UPCOMING_WAR_DATES.some((w) => w.day >= nextDay && w.day < nextDay + t.durationDays);
        return {
          ...t,
          dayStart: nextDay,
          warConflict: hitsWar,
          conflictNote: hitsWar ? "Hero upgrade overlaps scheduled War / CWL day!" : undefined,
        };
      })
    );
  };

  const removeTask = (id) => {
    setScheduleTasks((prev) => prev.filter((t) => t.id !== id));
    addToast("Upgrade Removed", "Removed item from schedule timeline.", "red");
  };

  const handleAddTask = (e) => {
    e.preventDefault();
    const hitsWar =
      newTask.category === "Heroes" &&
      UPCOMING_WAR_DATES.some((w) => w.day >= newTask.dayStart && w.day < newTask.dayStart + newTask.durationDays);

    setScheduleTasks((prev) => [
      ...prev,
      {
        ...newTask,
        id: `sch-${Date.now()}`,
        warConflict: hitsWar,
        conflictNote: hitsWar ? "Hero upgrade overlaps scheduled War / CWL day!" : undefined,
      },
    ]);
    setModalOpen(false);
    addToast("Upgrade Scheduled", `${newTask.name} added to timeline.`, "green");
  };

  const totalGoldNeeded = scheduleTasks.filter((t) => t.resource === "gold").reduce((s, t) => s + t.cost, 0);
  const totalElixirNeeded = scheduleTasks.filter((t) => t.resource === "elixir").reduce((s, t) => s + t.cost, 0);
  const totalDeNeeded = scheduleTasks.filter((t) => t.resource === "darkElixir").reduce((s, t) => s + t.cost, 0);

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Village Management" },
          { label: "Upgrade Schedule Planner" },
        ]}
        title="Upgrade Schedule Planner"
        subtitle="Coordinate builders, Laboratory, Hero downtime, and upcoming Clan War dates without conflicts."
        badge={{ label: "Simulated Schedule", tone: "sky" }}
        actions={
          <GameButton variant="gold" onClick={() => setModalOpen(true)}>
            <Plus className="w-4 h-4" /> Add Upgrade Task
          </GameButton>
        }
      />

      {/* Builder & Lab Availability */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
        {BUILDER_SLOTS.map((b) => (
          <GamePanel key={b.id} variant="forest" className="p-3.5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-sm font-extrabold text-[#FFF9E8] flex items-center gap-1.5">
                <Hammer className="w-4 h-4 text-[#F5BD45]" /> {b.name}
              </span>
              <GameBadge tone={b.status === "Available" ? "green" : "gold"}>{b.status}</GameBadge>
            </div>
            <p className="text-xs font-bold text-[#CBE4B6]">{b.task}</p>
            <ProgressBar value={b.progress} max={100} tone={b.status === "Available" ? "green" : "gold"} height="h-2" />
            <p className="text-[11px] font-bold text-[#9BE2FF]">
              {b.status === "Available" ? "Ready for assignment" : `Completes in ${b.remaining}`}
            </p>
          </GamePanel>
        ))}
      </div>

      {/* Resource Conflict & War Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Gold Budget Check</p>
          <div className="flex items-center justify-between text-sm font-black">
            <span className="flex items-center gap-1.5 text-white">
              <ResourceIcon type="gold" className="w-4 h-4" /> Needed: {(totalGoldNeeded / 1000000).toFixed(1)}M
            </span>
            <GameBadge tone={totalGoldNeeded > player.resources.gold ? "red" : "green"}>
              {totalGoldNeeded > player.resources.gold ? "Farm Needed" : "Covered"}
            </GameBadge>
          </div>
        </GamePanel>

        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Elixir Budget Check</p>
          <div className="flex items-center justify-between text-sm font-black">
            <span className="flex items-center gap-1.5 text-white">
              <ResourceIcon type="elixir" className="w-4 h-4" /> Needed: {(totalElixirNeeded / 1000000).toFixed(1)}M
            </span>
            <GameBadge tone={totalElixirNeeded > player.resources.elixir ? "red" : "green"}>
              {totalElixirNeeded > player.resources.elixir ? "Farm Needed" : "Covered"}
            </GameBadge>
          </div>
        </GamePanel>

        <GamePanel variant="wood" className="space-y-2">
          <p className="text-xs font-black uppercase text-[#FFD97D]">Dark Elixir Check</p>
          <div className="flex items-center justify-between text-sm font-black">
            <span className="flex items-center gap-1.5 text-white">
              <ResourceIcon type="darkElixir" className="w-4 h-4" /> Needed: {(totalDeNeeded / 1000).toFixed(0)}K
            </span>
            <GameBadge tone={totalDeNeeded > player.resources.darkElixir ? "red" : "green"}>
              {totalDeNeeded > player.resources.darkElixir ? "Shortfall Risk" : "Covered"}
            </GameBadge>
          </div>
        </GamePanel>
      </div>

      {/* Calendar / 14-Day Timeline */}
      <GamePanel variant="forest" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#497A4A] pb-2.5">
          <h2 className="font-display text-xl text-[#FFD97D] flex items-center gap-2">
            <CalendarClock className="w-5 h-5" /> 14-Day Builder & War Timeline (Simulated)
          </h2>
          <div className="flex flex-wrap gap-2">
            {UPCOMING_WAR_DATES.map((w) => (
              <GameBadge key={w.day} tone="red">
                Day {w.day}: {w.label}
              </GameBadge>
            ))}
          </div>
        </div>

        <div className="space-y-3">
          {scheduleTasks.map((task, idx) => (
            <div
              key={task.id}
              className={`p-3.5 rounded-xl border-2 space-y-2.5 ${
                task.warConflict
                  ? "bg-[#4A2220] border-[#D84B42]"
                  : "bg-[#15281C] border-[#3E6444]"
              }`}
            >
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <GameBadge tone="gold">{task.slot}</GameBadge>
                    <GameBadge tone={task.priority === "Critical" ? "red" : "sky"}>{task.priority}</GameBadge>
                    <span className="text-sm font-extrabold text-white">{task.name}</span>
                  </div>
                  <p className="text-xs font-bold text-[#CBE4B6] mt-1">
                    Starts Day {task.dayStart} • Duration: {task.durationDays}d • Cost:{" "}
                    {task.cost.toLocaleString()} {task.resource}
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-1.5">
                  <GameButton variant="stone" size="sm" onClick={() => shiftStartDay(task.id, -1)}>
                    Day -1
                  </GameButton>
                  <GameButton variant="stone" size="sm" onClick={() => shiftStartDay(task.id, 1)}>
                    Day +1
                  </GameButton>
                  <button
                    onClick={() => moveTask(idx, -1)}
                    className="p-1.5 rounded-lg bg-[#274A33] hover:bg-[#315B35] text-white"
                    title="Move up"
                  >
                    <ArrowUp className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={() => moveTask(idx, 1)}
                    className="p-1.5 rounded-lg bg-[#274A33] hover:bg-[#315B35] text-white"
                    title="Move down"
                  >
                    <ArrowDown className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={() => removeTask(task.id)}
                    className="p-1.5 rounded-lg bg-[#6D221D] hover:bg-[#D84B42] text-white"
                    title="Remove task"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Timeline Bar across 14 days */}
              <div className="relative h-6 rounded-lg bg-[#0E1B13] border border-[#325238] overflow-hidden flex items-center">
                <div
                  style={{
                    marginLeft: `${((task.dayStart - 1) / 14) * 100}%`,
                    width: `${Math.min(100, (task.durationDays / 14) * 100)}%`,
                  }}
                  className={`h-full rounded flex items-center px-2 text-[10px] font-black truncate ${
                    task.warConflict ? "bg-[#D84B42] text-white" : "bg-[#F5BD45] text-[#352012]"
                  }`}
                >
                  D{task.dayStart}–D{Math.min(14, task.dayStart + task.durationDays - 1)}
                </div>
              </div>

              {task.warConflict && (
                <div className="flex items-center gap-2 text-xs font-extrabold text-[#FFB4AF]">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{task.conflictNote}</span>
                </div>
              )}
            </div>
          ))}
        </div>
      </GamePanel>

      {/* Add Upgrade Modal */}
      <GameModal open={modalOpen} onClose={() => setModalOpen(false)} title="Schedule New Upgrade" maxWidth="max-w-lg">
        <form onSubmit={handleAddTask} className="space-y-3 text-sm">
          <div>
            <label className="text-xs font-black text-[#FFD97D] block mb-1">Upgrade Name</label>
            <input
              required
              value={newTask.name}
              onChange={(e) => setNewTask((p) => ({ ...p, name: e.target.value }))}
              className="w-full rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-2 text-white font-bold"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-black text-[#FFD97D] block mb-1">Assigned Slot</label>
              <select
                value={newTask.slot}
                onChange={(e) => setNewTask((p) => ({ ...p, slot: e.target.value }))}
                className="w-full rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-2 text-white font-bold"
              >
                <option>Builder #5</option>
                <option>Builder #6</option>
                <option>Laboratory</option>
                <option>Hero Queue</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-black text-[#FFD97D] block mb-1">Category</label>
              <select
                value={newTask.category}
                onChange={(e) => setNewTask((p) => ({ ...p, category: e.target.value }))}
                className="w-full rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-2 text-white font-bold"
              >
                <option>Defense</option>
                <option>Army</option>
                <option>Heroes</option>
                <option>Lab</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-black text-[#FFD97D] block mb-1">Start Day (1–12)</label>
              <input
                type="number"
                min="1"
                max="12"
                value={newTask.dayStart}
                onChange={(e) => setNewTask((p) => ({ ...p, dayStart: Number(e.target.value) }))}
                className="w-full rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-2 text-white font-bold"
              />
            </div>
            <div>
              <label className="text-xs font-black text-[#FFD97D] block mb-1">Duration (Days)</label>
              <input
                type="number"
                min="1"
                max="14"
                value={newTask.durationDays}
                onChange={(e) => setNewTask((p) => ({ ...p, durationDays: Number(e.target.value) }))}
                className="w-full rounded-xl bg-[#2E1A0E] border border-[#A66B3D] px-3 py-2 text-white font-bold"
              />
            </div>
          </div>
          <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#F5BD45]/50 text-xs font-bold text-[#FFD97D] flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 shrink-0" />
            Hero upgrades overlapping War Day 2, 5, or 8 will automatically trigger a war-conflict warning.
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <GameButton type="button" variant="stone" onClick={() => setModalOpen(false)}>Cancel</GameButton>
            <GameButton type="submit" variant="gold">Add to Schedule</GameButton>
          </div>
        </form>
      </GameModal>
    </div>
  );
}
