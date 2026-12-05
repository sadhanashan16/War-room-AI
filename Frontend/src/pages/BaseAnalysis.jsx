import React, { useState, useRef } from "react";
import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import {
  Upload,
  ZoomIn,
  ZoomOut,
  RotateCcw,
  Radar,
  ShieldAlert,
  Crosshair,
  Eye,
  CheckCircle2,
  ArrowRight,
  Image as ImageIcon,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import {
  DEFAULT_ENEMY_BASE,
  DETECTED_STRUCTURES,
  OVERLAY_MARKERS,
} from "../data/mockBaseAnalysis";
import { analyzeEnemyBaseDemo } from "../services/aiService";
import { EnemyWarBaseCanvas } from "../components/game-ui/ClashIcons";
import { PageHeader, GamePanel, GameButton, GameBadge } from "../components/game-ui/GameUI";

const OVERLAY_OPTIONS = [
  { key: "threatZones", label: "Threat Zones", color: "#D84B42" },
  { key: "defenseCoverage", label: "Defense Coverage", color: "#F5BD45" },
  { key: "entryPoints", label: "Entry Points", color: "#75A947" },
  { key: "funnelOpportunities", label: "Funnel Opportunities", color: "#55B9E8" },
  { key: "clanCastleRange", label: "Clan Castle Range", color: "#B65BDF" },
  { key: "trapZones", label: "Possible Trap Zones", color: "#FB923C" },
];

export default function BaseAnalysis() {
  const {
    uploadedBaseImage,
    setUploadedBaseImage,
    uploadedBaseName,
    setUploadedBaseName,
    baseAnalysisDone,
    setBaseAnalysisDone,
    addToast,
    backendStatus,
    liveAnalysis,
    liveStrategy,
    liveExecution,
    player,
    runRealBaseAnalysis,
    runRealWarRoom,
  } = useApp();

  const fileInputRef = useRef(null);
  const selectedFileRef = useRef(null);
  const [draggingFile, setDraggingFile] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [isPanning, setIsPanning] = useState(false);
  const panStart = useRef({ x: 0, y: 0 });

  const [activeOverlays, setActiveOverlays] = useState({
    threatZones: true,
    defenseCoverage: false,
    entryPoints: true,
    funnelOpportunities: true,
    clanCastleRange: false,
    trapZones: false,
  });

  const [selectedMarker, setSelectedMarker] = useState(DETECTED_STRUCTURES[0]);

  const structuresList =
    backendStatus === "online" && liveAnalysis?.structures?.length
      ? liveAnalysis.structures.map((s, idx) => {
          const rawThreat = (s.threat_level || "medium").toLowerCase();
          const threatLabel = rawThreat.charAt(0).toUpperCase() + rawThreat.slice(1);
          const confVal = s.confidence != null ? Math.round(s.confidence * 100) : null;
          return {
            id: s.id || `live-s-${idx}`,
            label: s.structure_type || s.name || "Structure",
            name: s.structure_type || s.name || "Structure",
            type: s.category || "Defense",
            level: s.level ?? "?",
            x: Math.round((s.x ?? 0.5) * 100),
            y: Math.round((s.y ?? 0.5) * 100),
            threat: threatLabel,
            confidence: confVal,
            source: s.source || "scout",
            note: `Source: ${s.source || "scout"}${liveAnalysis.is_mock ? " (MOCK)" : ""}`,
          };
        })
      : DETECTED_STRUCTURES;

  const threatZonesList =
    backendStatus === "online" && liveAnalysis?.threat_zones?.length
      ? liveAnalysis.threat_zones.map((tz, idx) => ({
          id: `live-tz-${idx}`,
          x: Math.round((tz.x ?? 0.5) * 100),
          y: Math.round((tz.y ?? 0.5) * 100),
          r: Math.round((tz.radius ?? 0.12) * 100),
          severity: tz.level || "high",
          detail: `Members: ${(tz.members || []).join(", ")} (score ${tz.threat_score})`,
        }))
      : OVERLAY_MARKERS.threatZones;

  const entryPointsList =
    backendStatus === "online" && liveAnalysis?.entry_points?.length
      ? liveAnalysis.entry_points.map((ep, idx) => ({
          id: `live-ep-${idx}`,
          x: Math.round((ep.x ?? 0.5) * 100),
          y: Math.round((ep.y ?? 0.5) * 100),
          label: `${ep.side} (Safety ${Math.round((ep.relative_safety ?? 0.5) * 100)}%)`,
          reason: ep.reason,
        }))
      : OVERLAY_MARKERS.entryPoints;

  const runFullScan = async (imageFile = selectedFileRef.current, targetName = uploadedBaseName) => {
    setScanning(true);
    try {
      if (backendStatus === "online") {
        const created = await runRealBaseAnalysis({
          name: targetName || "Enemy War Base",
          townHallLevel: player?.townHall || 15,
          imageFile,
        });
        if (created?.base?.id) {
          await runRealWarRoom({
            enemyBaseId: created.base.id,
            analysisId: created.analysis?.id,
          });
        }
      } else {
        await analyzeEnemyBaseDemo({ name: targetName });
        setBaseAnalysisDone(true);
        addToast("Base Analysis Complete (Offline Demo)", "Simulated structure detection & threat zones updated.", "green");
      }
    } finally {
      setScanning(false);
    }
  };

  const handleFile = (file) => {
    if (!file || !file.type.startsWith("image/")) {
      addToast("Unsupported File", "Please upload a PNG, JPG, or WebP village screenshot.", "red");
      return;
    }
    selectedFileRef.current = file;
    const reader = new FileReader();
    reader.onload = (e) => {
      setUploadedBaseImage(e.target.result);
      setUploadedBaseName(file.name);
      setBaseAnalysisDone(false);
      addToast("Screenshot Loaded", `Analyzing ${file.name} & generating War Room strategies...`, "sky");
      runFullScan(file, file.name).catch(() => {});
    };
    reader.readAsDataURL(file);
  };

  const handleAnalyze = async () => {
    await runFullScan(selectedFileRef.current, uploadedBaseName);
  };

  const handleUseDemoBase = () => {
    setUploadedBaseImage(null);
    setUploadedBaseName("Crimson Citadel (Demo TH15 Base)");
    setBaseAnalysisDone(true);
    setZoom(1);
    setPan({ x: 0, y: 0 });
    addToast("Demo Base Loaded", "Switched to built-in Crimson Citadel TH15 war base.", "gold");
  };

  const toggleOverlay = (key) => {
    setActiveOverlays((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handlePointerDown = (e) => {
    setIsPanning(true);
    panStart.current = { x: e.clientX - pan.x, y: e.clientY - pan.y };
  };

  const handlePointerMove = (e) => {
    if (!isPanning) return;
    setPan({ x: e.clientX - panStart.current.x, y: e.clientY - panStart.current.y });
  };

  const handlePointerUp = () => setIsPanning(false);

  return (
    <div className="space-y-6">
      <PageHeader
        breadcrumbs={[
          { label: "Kingdom", to: "/" },
          { label: "Battle Command" },
          { label: "Enemy Base Analysis" },
        ]}
        title="Enemy Base Analysis"
        subtitle="Upload an enemy village screenshot or inspect the built-in war target with interactive threat overlays."
        badge={{
          label: backendStatus === "online"
            ? (liveAnalysis?.is_mock ? "Backend Live (Mock Vision)" : "Backend Live")
            : "Offline Demo Output",
          tone: backendStatus === "online" ? "green" : "sky",
        }}
        actions={
          <>
            <GameButton variant="gold" onClick={handleAnalyze} disabled={scanning}>
              <Radar className={`w-4 h-4 ${scanning ? "animate-spin" : ""}`} />
              {scanning ? "Scanning Layout..." : "Analyze Base"}
            </GameButton>
            <Link to="/war-room/agents">
              <GameButton variant="green">
                Send to War Room <ArrowRight className="w-4 h-4" />
              </GameButton>
            </Link>
          </>
        }
      />

      {/* Upload & Controls Row */}
      <GamePanel variant="wood" className="space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDraggingFile(true);
            }}
            onDragLeave={() => setDraggingFile(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDraggingFile(false);
              handleFile(e.dataTransfer.files?.[0]);
            }}
            onClick={() => fileInputRef.current?.click()}
            className={`flex-1 cursor-pointer rounded-xl border-2 border-dashed px-4 py-3 flex items-center gap-3 transition-colors ${
              draggingFile
                ? "border-[#FFD97D] bg-[#F5BD45]/20"
                : "border-[#C78C56] bg-[#4C2C18]/70 hover:border-[#F5BD45]"
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={(e) => handleFile(e.target.files?.[0])}
            />
            <div className="p-2 rounded-lg bg-[#F5BD45] text-[#352012]">
              <Upload className="w-5 h-5" />
            </div>
            <div className="min-w-0">
              <p className="text-sm font-extrabold text-[#FFF9E8] truncate">
                Drag & drop enemy base screenshot or click to upload
              </p>
              <p className="text-xs font-bold text-[#E6CFAF] truncate">
                Active Target: {uploadedBaseName}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <GameButton variant="stone" size="sm" onClick={handleUseDemoBase}>
              <ImageIcon className="w-3.5 h-3.5" /> Load Demo Base
            </GameButton>
            <GameBadge tone={baseAnalysisDone ? "green" : "gold"}>
              {scanning ? "Analyzing..." : baseAnalysisDone ? "Scan Complete (Demo)" : "Pending Scan"}
            </GameBadge>
          </div>
        </div>

        {/* Overlay Toggles */}
        <div className="flex flex-wrap items-center gap-2 pt-1 border-t border-[#A66B3D]/50">
          <span className="text-xs font-black uppercase tracking-wider text-[#FFD97D] mr-1 flex items-center gap-1">
            <Eye className="w-3.5 h-3.5" /> Overlays:
          </span>
          {OVERLAY_OPTIONS.map((opt) => {
            const active = activeOverlays[opt.key];
            return (
              <button
                key={opt.key}
                onClick={() => toggleOverlay(opt.key)}
                className={`px-3 py-1 rounded-full text-xs font-extrabold border transition-all flex items-center gap-1.5 ${
                  active
                    ? "bg-[#1C3625] text-white border-[#F5BD45] shadow"
                    : "bg-[#4A2B18]/70 text-[#E6CFAF] border-[#8A5432] hover:border-[#C68B59]"
                }`}
              >
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: opt.color }} />
                {opt.label}
              </button>
            );
          })}
        </div>
      </GamePanel>

      {/* Main Canvas + Inspector Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        {/* Interactive Battlefield Viewport */}
        <GamePanel variant="forest" className="xl:col-span-8 p-3 sm:p-4 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <div>
              <h2 className="font-display text-lg text-[#FFD97D]">{DEFAULT_ENEMY_BASE.name}</h2>
              <p className="text-xs font-bold text-[#CBE4B6]">
                {DEFAULT_ENEMY_BASE.archetype} • Click markers to inspect • Drag to pan
              </p>
            </div>
            <div className="flex items-center gap-1.5">
              <GameButton
                variant="stone"
                size="sm"
                onClick={() => setZoom((z) => Math.min(2.2, +(z + 0.2).toFixed(1)))}
              >
                <ZoomIn className="w-3.5 h-3.5" />
              </GameButton>
              <GameButton
                variant="stone"
                size="sm"
                onClick={() => setZoom((z) => Math.max(0.8, +(z - 0.2).toFixed(1)))}
              >
                <ZoomOut className="w-3.5 h-3.5" />
              </GameButton>
              <GameButton
                variant="stone"
                size="sm"
                onClick={() => {
                  setZoom(1);
                  setPan({ x: 0, y: 0 });
                }}
              >
                <RotateCcw className="w-3.5 h-3.5" /> Reset
              </GameButton>
            </div>
          </div>

          {/* Pan/Zoom Viewport */}
          <div
            className="relative w-full aspect-[16/10] rounded-2xl overflow-hidden border-4 border-[#5C3A23] bg-[#2C4F28] cursor-grab active:cursor-grabbing select-none"
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerLeave={handlePointerUp}
          >
            <div
              className="w-full h-full relative origin-center transition-transform duration-75"
              style={{
                transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
              }}
            >
              {uploadedBaseImage ? (
                <img
                  src={uploadedBaseImage}
                  alt="Uploaded Enemy Base"
                  className="w-full h-full object-cover pointer-events-none"
                />
              ) : (
                <EnemyWarBaseCanvas />
              )}

              {/* Overlay Regions & Markers */}
              {baseAnalysisDone && (
                <div className="absolute inset-0">
                  {activeOverlays.threatZones &&
                    threatZonesList.map((tz) => (
                      <button
                        key={tz.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...tz, type: "Threat Zone", threat: tz.severity, confidence: 96, note: tz.detail });
                        }}
                        style={{
                          left: `${tz.x}%`,
                          top: `${tz.y}%`,
                          width: `${tz.r * 2}%`,
                          height: `${tz.r * 2.4}%`,
                        }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full bg-[#D84B42]/25 border-2 border-dashed border-[#FF7A72] hover:bg-[#D84B42]/40 transition-colors"
                        title={tz.label}
                      />
                    ))}

                  {activeOverlays.defenseCoverage &&
                    OVERLAY_MARKERS.defenseCoverage.map((dc) => (
                      <button
                        key={dc.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...dc, type: "Defense Coverage", threat: "High", confidence: 95, note: dc.detail });
                        }}
                        style={{
                          left: `${dc.x}%`,
                          top: `${dc.y}%`,
                          width: `${dc.r * 2}%`,
                          height: `${dc.r * 2.5}%`,
                        }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full bg-[#F5BD45]/15 border-2 border-[#F5BD45]/80"
                        title={dc.label}
                      />
                    ))}

                  {activeOverlays.clanCastleRange &&
                    OVERLAY_MARKERS.clanCastleRange.map((cc) => (
                      <button
                        key={cc.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...cc, type: "Clan Castle Range", threat: "High", confidence: 98, note: cc.detail });
                        }}
                        style={{
                          left: `${cc.x}%`,
                          top: `${cc.y}%`,
                          width: `${cc.r * 2}%`,
                          height: `${cc.r * 2.4}%`,
                        }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full bg-[#B65BDF]/20 border-2 border-dashed border-[#E39EFF]"
                        title={cc.label}
                      />
                    ))}

                  {activeOverlays.entryPoints &&
                    entryPointsList.map((ep) => (
                      <button
                        key={ep.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...ep, type: "Entry Point", threat: ep.score, confidence: 94, note: ep.detail });
                        }}
                        style={{ left: `${ep.x}%`, top: `${ep.y}%` }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 px-2 py-1 rounded-full bg-[#75A947] border-2 border-white text-[10px] font-black text-white shadow-lg hover:scale-110 transition-transform"
                      >
                        ENTRY {ep.score}
                      </button>
                    ))}

                  {activeOverlays.funnelOpportunities &&
                    OVERLAY_MARKERS.funnelOpportunities.map((fn) => (
                      <button
                        key={fn.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...fn, type: "Funnel Zone", threat: "Opportunity", confidence: 92, note: fn.detail });
                        }}
                        style={{ left: `${fn.x}%`, top: `${fn.y}%` }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 px-2 py-1 rounded-full bg-[#55B9E8] border-2 border-white text-[10px] font-black text-[#122633] shadow-lg hover:scale-110 transition-transform"
                      >
                        FUNNEL
                      </button>
                    ))}

                  {activeOverlays.trapZones &&
                    OVERLAY_MARKERS.trapZones.map((tr) => (
                      <button
                        key={tr.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedMarker({ ...tr, type: "Suspected Trap", threat: "Warning", confidence: 79, note: tr.detail });
                        }}
                        style={{ left: `${tr.x}%`, top: `${tr.y}%` }}
                        className="absolute -translate-x-1/2 -translate-y-1/2 px-2 py-0.5 rounded bg-[#FB923C] border border-white text-[10px] font-black text-[#351605] shadow"
                      >
                        TRAP?
                      </button>
                    ))}

                  {/* Clickable Structure Pins */}
                  {structuresList.slice(0, 9).map((st) => (
                    <button
                      key={st.id}
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedMarker(st);
                      }}
                      style={{ left: `${st.x}%`, top: `${st.y}%` }}
                      className={`absolute -translate-x-1/2 -translate-y-1/2 w-5 h-5 rounded-full border-2 flex items-center justify-center text-[9px] font-black transition-transform hover:scale-125 ${
                        selectedMarker?.id === st.id
                          ? "bg-[#F5BD45] border-white text-[#352012] scale-125 z-20"
                          : "bg-[#203D2B]/90 border-[#FFD97D] text-[#FFF9E8]"
                      }`}
                      title={st.label}
                    >
                      <Crosshair className="w-3 h-3" />
                    </button>
                  ))}
                </div>
              )}

              {/* Animated Scanning Beam */}
              {scanning && (
                <motion.div
                  initial={{ top: "0%" }}
                  animate={{ top: ["0%", "96%", "0%"] }}
                  transition={{ duration: 1.4, repeat: Infinity }}
                  className="absolute left-0 right-0 h-1.5 bg-gradient-to-r from-transparent via-[#55B9E8] to-transparent shadow-[0_0_20px_#55B9E8]"
                />
              )}
            </div>
          </div>

          {/* Selected Marker Detail Bar */}
          {selectedMarker && (
            <div className="coc-parchment p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-black uppercase tracking-wider px-2 py-0.5 rounded bg-[#70452B] text-[#FFD97D]">
                    {selectedMarker.type}
                  </span>
                  <h3 className="font-display text-lg text-[#352012]">{selectedMarker.label}</h3>
                </div>
                <p className="text-sm font-bold text-[#4A2E1A] mt-1">{selectedMarker.note}</p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <span className="px-2.5 py-1 rounded-lg bg-[#315B35] text-white text-xs font-extrabold">
                  {selectedMarker.confidence != null
                    ? `Confidence: ${selectedMarker.confidence}%`
                    : `Source: ${selectedMarker.source || "Scout"}`}
                  {backendStatus !== "online" ? " (Demo)" : ""}
                </span>
              </div>
            </div>
          )}
        </GamePanel>

        {/* Right Analysis Results & Live Strategy Panel */}
        <div className="xl:col-span-4 space-y-4">
          <GamePanel variant="wood" className="space-y-3">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-display text-lg text-[#FFD97D] flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-[#FF9B94]" />{" "}
                {backendStatus === "online" && liveAnalysis ? "Live Map & Threat Assessment" : "Threat Assessment (Demo)"}
              </h2>
              {backendStatus === "online" && liveAnalysis && (
                <GameBadge tone={liveAnalysis.is_mock ? "gold" : "green"}>
                  {liveAnalysis.analyzer || "opencv"}
                </GameBadge>
              )}
            </div>
            <p className="text-xs font-semibold text-[#F7EED7] leading-relaxed">
              {backendStatus === "online" && liveAnalysis?.summary
                ? liveAnalysis.summary
                : DEFAULT_ENEMY_BASE.summary}
            </p>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]/50">
                <p className="text-[#E6CFAF] font-bold">Best Entry Side</p>
                <p className="text-sm font-black text-[#9BE2FF]">
                  {backendStatus === "online" && entryPointsList.length
                    ? entryPointsList[0].label
                    : "Air Favored (84%)"}
                </p>
              </div>
              <div className="p-2.5 rounded-xl bg-[#4A2B18] border border-[#A66B3D]/50">
                <p className="text-[#E6CFAF] font-bold">OpenCV Map Scan</p>
                <p className="text-xs font-black text-[#FFD97D] mt-0.5">
                  {backendStatus === "online" && liveAnalysis?.image_metadata?.width
                    ? `${liveAnalysis.image_metadata.width}×${liveAnalysis.image_metadata.height} · ${liveAnalysis.image_metadata.contour_count ?? 0} contours`
                    : "Hound + 2 Headhunters"}
                </p>
              </div>
            </div>
          </GamePanel>

          {/* Live AI Agent & Model Strategies Panel */}
          <GamePanel variant="forest" className="space-y-3">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-display text-lg text-[#FFD97D]">AI Agent Strategies</h2>
              <GameBadge tone={liveStrategy ? (liveStrategy.approved ? "green" : "gold") : "sky"}>
                {scanning
                  ? "Agents Running..."
                  : liveStrategy
                  ? liveStrategy.approved
                    ? "Approved"
                    : "Needs Review"
                  : "Awaiting Scan"}
              </GameBadge>
            </div>
            {liveStrategy ? (
              <div className="space-y-2.5">
                <div className="p-3 rounded-xl bg-[#1A3323]/90 border border-[#F5BD45]/60 space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-black text-[#FFF9E8]">{liveStrategy.name}</span>
                    {liveStrategy.confidence != null && (
                      <span className="text-[11px] font-black text-[#9FE062]">
                        {Math.round(liveStrategy.confidence * 100)}% conf
                      </span>
                    )}
                  </div>
                  {liveStrategy.summary && (
                    <p className="text-xs font-semibold text-[#CBE4B6]">{liveStrategy.summary}</p>
                  )}
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {(liveStrategy.army_composition || []).slice(0, 5).map((tr, i) => (
                      <span
                        key={i}
                        className="px-2 py-0.5 rounded bg-[#315B35] text-[10px] font-bold text-[#FFF9E8]"
                      >
                        {tr.count ? `${tr.count}× ` : ""}
                        {tr.name || tr.troop || tr}
                      </span>
                    ))}
                  </div>
                  {liveExecution && (
                    <p className="text-[11px] font-bold text-[#9BE2FF] pt-1">
                      Agents: Scout → Tactician → Critic ({liveExecution.revision_count ?? 0} revisions) → Chief Reviewer
                    </p>
                  )}
                </div>

                {(liveStrategy.alternatives || []).length > 0 && (
                  <div className="space-y-1.5">
                    <p className="text-[11px] font-extrabold uppercase tracking-wider text-[#E6CFAF]">
                      Alternative Strategies
                    </p>
                    {liveStrategy.alternatives.slice(0, 2).map((alt, idx) => (
                      <div
                        key={idx}
                        className="p-2 rounded-lg bg-[#1A3323]/70 border border-[#3E6444] flex items-center justify-between gap-2"
                      >
                        <span className="text-xs font-bold text-[#FFF9E8] truncate">
                          {alt.name || alt.strategy_name || "Alternative"}
                        </span>
                        <span className="text-[10px] font-bold text-[#FFD97D] shrink-0">
                          {alt.fit_score != null ? `${Math.round(alt.fit_score * 100)}%` : "Alt"}
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                <div className="flex items-center gap-2 pt-1">
                  <Link to="/battle/blueprint" className="flex-1">
                    <GameButton variant="gold" className="w-full justify-center text-xs">
                      View Blueprint
                    </GameButton>
                  </Link>
                  <Link to="/war-room/agents" className="flex-1">
                    <GameButton variant="green" className="w-full justify-center text-xs">
                      War Room
                    </GameButton>
                  </Link>
                </div>
              </div>
            ) : (
              <p className="text-xs font-semibold text-[#CBE4B6]">
                Upload an enemy base image or click &ldquo;Analyze Base&rdquo; to run OpenCV map analysis and generate Scout/Tactician/Critic/Chief strategies here.
              </p>
            )}
          </GamePanel>

          <GamePanel variant="forest" className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-lg text-[#FFD97D]">Detected Structures</h2>
              <GameBadge tone="sky">{structuresList.length} Groups</GameBadge>
            </div>
            <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
              {structuresList.map((st) => (
                <button
                  key={st.id}
                  onClick={() => setSelectedMarker(st)}
                  className={`w-full text-left p-2.5 rounded-xl border transition-all flex items-center justify-between gap-2 ${
                    selectedMarker?.id === st.id
                      ? "bg-[#315B35] border-[#F5BD45]"
                      : "bg-[#1A3323]/80 border-[#3E6444] hover:border-[#9BE2FF]"
                  }`}
                >
                  <div className="min-w-0">
                    <div className="flex items-center gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5 text-[#9FE062] shrink-0" />
                      <span className="text-xs font-extrabold text-[#FFF9E8] truncate">
                        {st.label}
                      </span>
                    </div>
                    <p className="text-[11px] font-semibold text-[#CBE4B6] truncate mt-0.5">
                      {st.note}
                    </p>
                  </div>
                  <div className="text-right shrink-0">
                    <span
                      className={`text-[10px] font-black px-2 py-0.5 rounded-full ${
                        st.threat === "Critical"
                          ? "bg-[#D84B42] text-white"
                          : st.threat === "High"
                          ? "bg-[#F5BD45] text-[#352012]"
                          : "bg-[#55B9E8]/25 text-[#9BE2FF]"
                      }`}
                    >
                      {st.threat}
                    </span>
                    <p className="text-[10px] font-bold text-[#B3D69A] mt-0.5">
                      {st.confidence != null ? `${st.confidence}%` : st.source || "Rule"}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          </GamePanel>
        </div>
      </div>
    </div>
  );
}
