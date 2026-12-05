import React, { useState, useRef, useEffect } from "react";
import { Link } from "react-router-dom";
import {
  ZoomIn,
  ZoomOut,
  RotateCcw,
  Layers,
  AlertTriangle,
  Bot,
  ListOrdered,
  Map as MapIcon,
  ArrowRight,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { BLUEPRINT_ANNOTATIONS, BLUEPRINT_PATHS } from "../data/mockStrategies";
import { EnemyWarBaseCanvas } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

const LAYER_META = [
  { key: "deployment", label: "Deployments", color: "#F5BD45" },
  { key: "funnel", label: "Funnel Zones", color: "#55B9E8" },
  { key: "direction", label: "Main Direction", color: "#75A947" },
  { key: "hero", label: "Heroes", color: "#B65BDF" },
  { key: "spell", label: "Spell Zones", color: "#38BDF8" },
  { key: "threat", label: "High Threats", color: "#D84B42" },
  { key: "cleanup", label: "Cleanup", color: "#A3E635" },
];

export default function AttackBlueprint() {
  const {
    uploadedBaseImage,
    activeStrategy,
    setCompanionOpen,
    setCompanionMinimized,
    setCurrentAttackStep,
    backendStatus,
    liveBlueprint,
    liveStrategy,
  } = useApp();

  const [detailMode, setDetailMode] = useState("detailed"); // simplified | detailed
  const [viewMode, setViewMode] = useState("blueprint"); // blueprint | steps
  const [showPaths, setShowPaths] = useState(true);
  const [visibleLayers, setVisibleLayers] = useState(
    Object.fromEntries(LAYER_META.map((l) => [l.key, true]))
  );
  const [selectedAnnotation, setSelectedAnnotation] = useState(BLUEPRINT_ANNOTATIONS[0]);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isPanning, setIsPanning] = useState(false);
  const panStart = useRef({ x: 0, y: 0 });

  const liveAnnots =
    backendStatus === "online" && liveBlueprint?.annotations?.length
      ? liveBlueprint.annotations.map((a, idx) => {
          const matchingStep = (liveStrategy?.steps || []).find(
            (s) => a.step_number && s.step_number === a.step_number
          );
          const layer =
            a.annotation_type === "threat_zone" || a.annotation_type === "important_structure"
              ? "threat"
              : a.annotation_type === "spell_marker"
              ? "spell"
              : a.annotation_type === "attack_direction"
              ? "direction"
              : a.annotation_type === "entry_point"
              ? "funnel"
              : "deployment";
          const typeLabel = (a.annotation_type || "deployment")
            .replace(/_/g, " ")
            .replace(/\b\w/g, (c) => c.toUpperCase());
          const stepTitle =
            a.label || matchingStep?.action || `${typeLabel} #${a.step_number || idx + 1}`;
          return {
            id: a.id || `bp-${idx}`,
            step: a.step_number || idx + 1,
            layer,
            type: typeLabel,
            title: stepTitle,
            label: stepTitle,
            x: Math.round(((a.points?.[0]?.x) ?? 0.5) * 100),
            y: Math.round(((a.points?.[0]?.y) ?? 0.5) * 100),
            action: matchingStep?.action || a.explanation || stepTitle,
            reason:
              a.explanation ||
              matchingStep?.purpose ||
              matchingStep?.explanation ||
              "Generated from live Scout & Tactician map analysis.",
            troops: matchingStep?.unit_name
              ? `${matchingStep.quantity ? `${matchingStep.quantity}x ` : ""}${matchingStep.unit_name}`
              : typeLabel,
            warning:
              a.annotation_type === "threat_zone"
                ? a.explanation || "High-DPS threat zone — plan Freeze/Warden timing carefully."
                : matchingStep?.timing_cue || "Verify funnel and watch Clan Castle / trap triggers.",
            detail: a.explanation || "",
            detailedOnly: false,
          };
        })
      : BLUEPRINT_ANNOTATIONS;

  useEffect(() => {
    if (liveAnnots.length > 0) {
      setSelectedAnnotation(liveAnnots[0]);
    }
  }, [liveBlueprint, backendStatus]);

  const pathsList =
    backendStatus === "online" && liveBlueprint?.annotations?.length
      ? liveBlueprint.annotations
          .filter((a) => (a.points || []).length >= 2 || a.annotation_type === "attack_direction")
          .map((a, idx) => {
            const pts = (a.points || []).map((p) => `${Math.round(p.x * 100)},${Math.round(p.y * 100)}`);
            if (pts.length === 1) pts.push("50,50");
            return {
              id: `live-path-${idx}`,
              points: pts.join(" "),
              color: a.style?.color || (idx % 2 === 0 ? "#F5BD45" : "#55B9E8"),
              dashed: a.annotation_type !== "attack_direction",
            };
          })
      : BLUEPRINT_PATHS;

  const spellRings =
    backendStatus === "online" && liveBlueprint?.annotations?.length
      ? liveBlueprint.annotations
          .filter((a) => a.annotation_type === "spell_marker" || a.annotation_type === "threat_zone")
          .slice(0, 4)
          .map((a, idx) => ({
            id: `live-ring-${idx}`,
            cx: Math.round(((a.points?.[0]?.x) ?? 0.5) * 100),
            cy: Math.round(((a.points?.[0]?.y) ?? 0.5) * 100),
            r: Math.round(((a.radius) ?? 0.09) * 100),
            color: a.annotation_type === "threat_zone" ? "#EF4444" : "#38BDF8",
          }))
      : [{ id: "demo-ring", cx: 54, cy: 47, r: 9.5, color: "#38BDF8" }];

  const filteredAnnotations = liveAnnots.filter((a) => {
    if (detailMode === "simplified" && a.detailedOnly) return false;
    return visibleLayers[a.layer] ?? true;
  });

  const toggleLayer = (key) => {
    setVisibleLayers((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleSelectAnnotation = (ann) => {
    setSelectedAnnotation(ann);
    const stepIdx = Math.min(6, Math.max(0, ann.step - 1));
    setCurrentAttackStep(stepIdx);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Battle Command" },
          { label: "Attack Blueprints" },
        ]}
        title="Annotated Attack Blueprints"
        subtitle={`Visual tactical map for ${(backendStatus === "online" && liveStrategy?.name) || activeStrategy.name}. Click numbered markers to inspect timing, troops, and warnings.`}
        badge={{ label: "Major USP • Interactive Map", tone: "gold" }}
        actions={
          <>
            <GameButton
              variant="gold"
              onClick={() => {
                setCurrentAttackStep(0);
                setCompanionOpen(true);
                setCompanionMinimized(false);
                window.dispatchEvent(new CustomEvent("warroom:popout-companion"));
              }}
            >
              <Bot className="w-4 h-4" /> Launch Companion Popup
            </GameButton>
            <Link to="/battle/progress">
              <GameButton variant="green">
                Track Attack <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
          </>
        }
      />

      {/* Toolbar */}
      <GamePanel variant="wood" className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <GameButton
              variant={viewMode === "blueprint" ? "gold" : "stone"}
              size="sm"
              onClick={() => setViewMode("blueprint")}
            >
              <MapIcon className="w-3.5 h-3.5" /> Blueprint Canvas
            </GameButton>
            <GameButton
              variant={viewMode === "steps" ? "gold" : "stone"}
              size="sm"
              onClick={() => setViewMode("steps")}
            >
              <ListOrdered className="w-3.5 h-3.5" /> Step-by-Step View
            </GameButton>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setDetailMode(detailMode === "detailed" ? "simplified" : "detailed")}
              className="px-3 py-1.5 rounded-xl bg-[#274A33] border border-[#F5BD45]/70 text-xs font-extrabold text-[#FFD97D]"
            >
              Mode: {detailMode === "detailed" ? "Detailed (8 Steps)" : "Simplified (6 Core)"}
            </button>
            <button
              onClick={() => setShowPaths((p) => !p)}
              className={`px-3 py-1.5 rounded-xl border text-xs font-extrabold ${
                showPaths
                  ? "bg-[#55B9E8]/20 border-[#55B9E8] text-[#9BE2FF]"
                  : "bg-[#4A2B18] border-[#8A5432] text-[#E6CFAF]"
              }`}
            >
              {showPaths ? "Paths: Visible" : "Paths: Hidden"}
            </button>
          </div>
        </div>

        {/* Layer Filter Chips */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[#A66B3D]/50">
          <span className="text-xs font-black uppercase text-[#FFD97D] flex items-center gap-1 mr-1">
            <Layers className="w-3.5 h-3.5" /> Layers:
          </span>
          {LAYER_META.map((layer) => {
            const active = visibleLayers[layer.key];
            return (
              <button
                key={layer.key}
                onClick={() => toggleLayer(layer.key)}
                className={`px-2.5 py-1 rounded-full text-xs font-extrabold border flex items-center gap-1.5 transition-all ${
                  active
                    ? "bg-[#1C3625] text-white border-[#F5BD45]"
                    : "bg-[#4A2B18]/60 text-[#D7C4AD] border-[#8A5432] opacity-70"
                }`}
              >
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: layer.color }} />
                {layer.label}
              </button>
            );
          })}
        </div>
      </GamePanel>

      {viewMode === "blueprint" ? (
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
          {/* Interactive Battlefield Canvas */}
          <GamePanel variant="forest" className="xl:col-span-8 p-3 sm:p-4 space-y-3">
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs font-extrabold text-[#CBE4B6]">
                Click numbered markers • Drag canvas to pan • Use Companion for step cues
              </p>
              <div className="flex items-center gap-1.5">
                <GameButton variant="stone" size="sm" onClick={() => setZoom((z) => Math.min(2.2, +(z + 0.2).toFixed(1)))}>
                  <ZoomIn className="w-3.5 h-3.5" />
                </GameButton>
                <GameButton variant="stone" size="sm" onClick={() => setZoom((z) => Math.max(0.8, +(z - 0.2).toFixed(1)))}>
                  <ZoomOut className="w-3.5 h-3.5" />
                </GameButton>
                <GameButton variant="stone" size="sm" onClick={() => { setZoom(1); setPan({ x: 0, y: 0 }); }}>
                  <RotateCcw className="w-3.5 h-3.5" /> Reset
                </GameButton>
              </div>
            </div>

            <div
              className="relative w-full aspect-[16/10] rounded-2xl overflow-hidden border-4 border-[#5C3A23] bg-[#2C4F28] cursor-grab active:cursor-grabbing select-none"
              onPointerDown={(e) => {
                setIsPanning(true);
                panStart.current = { x: e.clientX - pan.x, y: e.clientY - pan.y };
              }}
              onPointerMove={(e) => {
                if (!isPanning) return;
                setPan({ x: e.clientX - panStart.current.x, y: e.clientY - panStart.current.y });
              }}
              onPointerUp={() => setIsPanning(false)}
              onPointerLeave={() => setIsPanning(false)}
            >
              <div
                className="w-full h-full relative origin-center transition-transform duration-75"
                style={{ transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})` }}
              >
                {uploadedBaseImage ? (
                  <img src={uploadedBaseImage} alt="Enemy Base" className="w-full h-full object-cover pointer-events-none" />
                ) : (
                  <EnemyWarBaseCanvas />
                )}

                {/* SVG Movement Paths & Spell Rings */}
                <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="absolute inset-0 w-full h-full pointer-events-none">
                  <defs>
                    <marker id="arrowGold" markerWidth="4" markerHeight="4" refX="2.5" refY="2" orient="auto">
                      <polygon points="0 0, 4 2, 0 4" fill="#F5BD45" />
                    </marker>
                    <marker id="arrowSky" markerWidth="4" markerHeight="4" refX="2.5" refY="2" orient="auto">
                      <polygon points="0 0, 4 2, 0 4" fill="#55B9E8" />
                    </marker>
                  </defs>

                  {showPaths &&
                    pathsList.map((p) => (
                      <polyline
                        key={p.id}
                        points={p.points}
                        fill="none"
                        stroke={p.color}
                        strokeWidth="1.2"
                        strokeDasharray={p.dashed ? "2.2 1.4" : undefined}
                        markerEnd={p.color === "#55B9E8" ? "url(#arrowSky)" : "url(#arrowGold)"}
                        opacity="0.92"
                      />
                    ))}

                  {/* Spell / Threat Highlight Regions */}
                  {visibleLayers.spell &&
                    spellRings.map((ring) => (
                      <circle
                        key={ring.id}
                        cx={ring.cx}
                        cy={ring.cy}
                        r={ring.r}
                        fill={ring.color}
                        fillOpacity="0.18"
                        stroke={ring.color}
                        strokeWidth="0.7"
                        strokeDasharray="1.8 1"
                      />
                    ))}
                </svg>

                {/* Numbered Annotation Markers */}
                {filteredAnnotations.map((ann) => {
                  const layerObj = LAYER_META.find((l) => l.key === ann.layer);
                  const isSelected = selectedAnnotation?.id === ann.id;
                  return (
                    <button
                      key={ann.id}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleSelectAnnotation(ann);
                      }}
                      style={{
                        left: `${ann.x}%`,
                        top: `${ann.y}%`,
                        backgroundColor: layerObj?.color || "#F5BD45",
                      }}
                      className={`absolute -translate-x-1/2 -translate-y-1/2 w-8 h-8 rounded-full border-2 font-black text-xs text-[#1B130B] shadow-xl flex items-center justify-center transition-transform hover:scale-125 ${
                        isSelected ? "border-white ring-4 ring-[#F5BD45]/70 scale-125 z-20" : "border-[#1C140D] z-10"
                      }`}
                      title={`Step ${ann.step}: ${ann.title}`}
                    >
                      {ann.step}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Active Annotation Card */}
            {selectedAnnotation && (
              <div className="coc-parchment p-4 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-[#70452B] text-[#FFD97D] text-xs font-black">
                      STEP {selectedAnnotation.step} • {selectedAnnotation.type}
                    </span>
                    <h3 className="font-display text-lg text-[#352012]">{selectedAnnotation.title}</h3>
                  </div>
                  <span className="text-xs font-black text-[#315B35]">{selectedAnnotation.troops}</span>
                </div>
                <p className="text-sm font-extrabold text-[#352012]">{selectedAnnotation.action}</p>
                <p className="text-xs font-bold text-[#5C3A23]">
                  <span className="font-black">Reason:</span> {selectedAnnotation.reason}
                </p>
                <div className="p-2.5 rounded-xl bg-[#D84B42]/15 border border-[#D84B42]/50 flex items-center gap-2 text-xs font-extrabold text-[#8E1C16]">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{selectedAnnotation.warning}</span>
                </div>
              </div>
            )}
          </GamePanel>

          {/* Numbered Sequence Panel */}
          <GamePanel variant="wood" className="xl:col-span-4 space-y-3">
            <div className="flex items-center justify-between border-b border-[#A66B3D]/60 pb-2">
              <h2 className="font-display text-lg text-[#FFD97D]">Deployment Sequence</h2>
              <GameBadge tone="gold">{filteredAnnotations.length} Markers</GameBadge>
            </div>
            <div className="space-y-2 max-h-[540px] overflow-y-auto pr-1">
              {filteredAnnotations.map((ann) => {
                const isSelected = selectedAnnotation?.id === ann.id;
                return (
                  <button
                    key={ann.id}
                    onClick={() => handleSelectAnnotation(ann)}
                    className={`w-full text-left p-3 rounded-xl border-2 transition-all ${
                      isSelected
                        ? "bg-[#23432E] border-[#F5BD45]"
                        : "bg-[#4A2B18]/80 border-[#8A5432] hover:border-[#F5BD45]/70"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-black text-[#FFD97D]">
                        STEP {ann.step} — {ann.title}
                      </span>
                      <span className="text-[10px] font-bold text-[#9BE2FF]">{ann.type}</span>
                    </div>
                    <p className="text-xs font-semibold text-[#F7EED7] mt-1">{ann.action}</p>
                  </button>
                );
              })}
            </div>
          </GamePanel>
        </div>
      ) : (
        /* Step-by-Step Grid View */
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredAnnotations.map((ann) => (
            <GamePanel key={ann.id} variant="parchment" className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="px-2.5 py-0.5 rounded-full bg-[#70452B] text-[#FFD97D] text-xs font-black">
                  STEP {ann.step} • {ann.type}
                </span>
                <span className="text-xs font-black text-[#315B35]">{ann.troops}</span>
              </div>
              <h3 className="font-display text-xl text-[#352012]">{ann.title}</h3>
              <p className="text-sm font-extrabold text-[#352012]">{ann.action}</p>
              <p className="text-xs font-bold text-[#5C3A23]">Why: {ann.reason}</p>
              <div className="p-2 rounded-lg bg-[#D84B42]/15 text-xs font-extrabold text-[#8E1C16] flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 shrink-0" /> {ann.warning}
              </div>
            </GamePanel>
          ))}
        </div>
      )}
    </div>
  );
}
