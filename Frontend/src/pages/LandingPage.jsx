import React, { useState } from "react";
import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import {
  Radar,
  Cpu,
  Swords,
  Lightbulb,
  Map,
  Bot,
  RefreshCw,
  Castle,
  ArrowRight,
  ChevronRight,
  Menu,
  X,
  ShieldCheck,
  Sparkles,
  CheckCircle2,
  Eye,
  Compass,
  Gavel,
  Award,
  TrendingUp,
} from "lucide-react";
import { WarShieldCrest } from "../components/game-ui/ClashIcons";
import { GameButton, GameBadge } from "../components/game-ui/GameUI";

const FEATURES = [
  {
    icon: Radar,
    title: "Enemy Base Analysis",
    desc: "Understand enemy defensive layouts, threat zones, and structural weaknesses with automated scouting.",
    accent: "#55B9E8",
  },
  {
    icon: Cpu,
    title: "Multi-Agent War Room",
    desc: "Specialized AI agents collaborate, debate, and refine attack plans before you deploy a single troop.",
    accent: "#F5BD45",
  },
  {
    icon: Swords,
    title: "Personalized Attack Strategy",
    desc: "Recommendations adapt to your player preferences, battle history, and available troop & hero levels.",
    accent: "#9FE062",
  },
  {
    icon: Lightbulb,
    title: "Explainable AI",
    desc: "Understand why the system recommends a strategy with clear evidence, risks, and rejected alternatives.",
    accent: "#FFD97D",
  },
  {
    icon: Map,
    title: "Annotated Attack Blueprints",
    desc: "Inspect strategic attack routes, spell rings, deployment zones, and priority targets on the map.",
    accent: "#38BDF8",
  },
  {
    icon: Bot,
    title: "Battle Companion",
    desc: "Receive contextual step-by-step deployment cues and timing warnings right over your blueprint.",
    accent: "#B65BDF",
  },
  {
    icon: RefreshCw,
    title: "Adaptive Recommendations",
    desc: "Improve future war recommendations using post-battle outcomes, star ratings, and player feedback.",
    accent: "#75A947",
  },
  {
    icon: Castle,
    title: "Village Intelligence",
    desc: "Track Town Hall, hero, and defense progression while optimizing builder schedules and upgrade priorities.",
    accent: "#FB923C",
  },
];

const WORKFLOW_STEPS = [
  {
    step: "01",
    title: "CONNECT",
    desc: "Access your WARROOM AI player profile and provide relevant village information.",
    icon: ShieldCheck,
  },
  {
    step: "02",
    title: "ANALYZE",
    desc: "Upload an enemy base screenshot and provide available army details.",
    icon: Radar,
  },
  {
    step: "03",
    title: "COLLABORATE",
    desc: "Specialized AI agents analyze the base, develop a strategy, and critique the proposed plan.",
    icon: Cpu,
  },
  {
    step: "04",
    title: "OPTIMIZE",
    desc: "Receive personalized attack recommendations, annotated blueprints, and step-by-step guidance.",
    icon: Map,
  },
  {
    step: "05",
    title: "IMPROVE",
    desc: "Review your performance and use historical insights to improve future strategies.",
    icon: TrendingUp,
  },
];

const AGENTS = [
  {
    role: "Scout Agent",
    badge: "Recon & Map Intelligence",
    icon: Eye,
    color: "#55B9E8",
    responsibilities: [
      "Identifies threats, core defenses, and structural clusters",
      "Highlights compartment weaknesses and Clan Castle risks",
      "Scores candidate entry points and funnel opportunities",
    ],
    handoff: "Sends structured base map + threat zones →",
  },
  {
    role: "Battle Strategist Agent",
    badge: "Tactical Planner",
    icon: Compass,
    color: "#F5BD45",
    responsibilities: [
      "Develops tailored attack strategies from Scout intelligence",
      "Builds troop & spell compositions matched to your levels",
      "Plots phased deployment steps and timing sequences",
    ],
    handoff: "Submits candidate war plan for critique →",
  },
  {
    role: "Critic Agent",
    badge: "Adversarial Auditor",
    icon: Gavel,
    color: "#FF8A80",
    responsibilities: [
      "Evaluates the proposed strategy for pathing & DPS flaws",
      "Flags unresolved trap, funnel, or spell-timing risks",
      "Triggers revision rounds if critical vulnerabilities remain",
    ],
    handoff: "Returns objections or clearance →",
  },
  {
    role: "Chief Reviewer Agent",
    badge: "Final Commander",
    icon: Award,
    color: "#9FE062",
    responsibilities: [
      "Consolidates findings from Scout, Strategist, and Critic",
      "Verifies confidence, assumptions, and risk mitigations",
      "Delivers the final approved strategy & Battle Blueprint",
    ],
    handoff: "Publishes final War Room briefing ✓",
  },
];

const USPS = [
  {
    title: "Explainable AI Decisions",
    desc: "Every recommendation includes supporting tactical evidence, key assumptions, known risks, and why competing archetypes were rejected.",
    tag: "Transparent Reasoning",
    icon: Lightbulb,
  },
  {
    title: "Battle Companion with Annotations & Actionable Steps",
    desc: "Pair interactive map annotations with a floating step-by-step Battle Companion so every phase—funnel, core push, and cleanup—stays on track.",
    tag: "Live Execution Aid",
    icon: Bot,
  },
  {
    title: "Personalized Moves via Rule-Based & Statistical Intelligence",
    desc: "Strategies combine Clash of Clans tactical rules with statistical analysis of your past battles, preferred styles, and troop readiness.",
    tag: "Player-Adapted",
    icon: Sparkles,
  },
  {
    title: "Adaptive Recommendations with Future RL Integration",
    desc: "Post-battle feedback loops continuously refine future suggestions, built on an architecture ready for reinforcement learning policy upgrades.",
    tag: "Continuous Learning",
    icon: RefreshCw,
  },
];

const CURRENT_YEAR = new Date().getFullYear();

export default function LandingPage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const prefersReducedMotion = useReducedMotion();

  const scrollToSection = (id) => {
    setMobileMenuOpen(false);
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
  };

  return (
    <div id="home" className="min-h-screen bg-coc-meadow text-[#FFF9E8] flex flex-col overflow-x-hidden">
      {/* SECTION 1: STICKY NAVIGATION BAR */}
      <header className="sticky top-0 z-50 border-b-2 border-[#497A4A] bg-[#162C1E]/95 backdrop-blur-md shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <a
            href="#home"
            onClick={(e) => {
              e.preventDefault();
              scrollToSection("home");
            }}
            className="flex items-center gap-3 shrink-0"
          >
            <WarShieldCrest className="w-10 h-10" />
            <div className="leading-tight">
              <span className="block font-display text-xl text-[#FFD97D] coc-text-shadow">
                WARROOM AI
              </span>
              <span className="block text-[10px] font-extrabold uppercase tracking-[0.18em] text-[#9FE062]">
                CLASH STRATEGIST
              </span>
            </div>
          </a>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center gap-6 text-sm font-extrabold text-[#E6F2D9]">
            <button onClick={() => scrollToSection("home")} className="hover:text-[#FFD97D] transition-colors">
              Home
            </button>
            <button onClick={() => scrollToSection("features")} className="hover:text-[#FFD97D] transition-colors">
              Features
            </button>
            <button onClick={() => scrollToSection("how-it-works")} className="hover:text-[#FFD97D] transition-colors">
              How It Works
            </button>
            <button onClick={() => scrollToSection("about")} className="hover:text-[#FFD97D] transition-colors">
              About
            </button>
          </nav>

          <div className="hidden md:flex items-center gap-3 shrink-0">
            <Link to="/login">
              <GameButton variant="stone" size="sm">
                Login
              </GameButton>
            </Link>
            <Link to="/login">
              <GameButton variant="gold" size="sm">
                Get Started <ArrowRight className="w-3.5 h-3.5" />
              </GameButton>
            </Link>
          </div>

          {/* Mobile Menu Toggle */}
          <button
            type="button"
            aria-label={mobileMenuOpen ? "Close navigation menu" : "Open navigation menu"}
            onClick={() => setMobileMenuOpen((v) => !v)}
            className="md:hidden p-2 rounded-xl bg-[#274A33] border border-[#497A4A] text-[#FFD97D]"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {/* Mobile Drawer */}
        {mobileMenuOpen && (
          <div className="md:hidden border-t border-[#497A4A]/70 bg-[#183121] px-4 py-4 space-y-3">
            <div className="flex flex-col gap-2 text-sm font-extrabold text-[#E6F2D9]">
              <button onClick={() => scrollToSection("home")} className="text-left py-1.5 hover:text-[#FFD97D]">
                Home
              </button>
              <button onClick={() => scrollToSection("features")} className="text-left py-1.5 hover:text-[#FFD97D]">
                Features
              </button>
              <button onClick={() => scrollToSection("how-it-works")} className="text-left py-1.5 hover:text-[#FFD97D]">
                How It Works
              </button>
              <button onClick={() => scrollToSection("about")} className="text-left py-1.5 hover:text-[#FFD97D]">
                About
              </button>
            </div>
            <div className="flex items-center gap-2 pt-2 border-t border-[#497A4A]/50">
              <Link to="/login" className="flex-1" onClick={() => setMobileMenuOpen(false)}>
                <GameButton variant="stone" size="sm" className="w-full">
                  Login
                </GameButton>
              </Link>
              <Link to="/login" className="flex-1" onClick={() => setMobileMenuOpen(false)}>
                <GameButton variant="gold" size="sm" className="w-full">
                  Get Started
                </GameButton>
              </Link>
            </div>
          </div>
        )}
      </header>

      <main className="flex-1">
        {/* SECTION 2: HERO SECTION */}
        <section className="relative py-14 sm:py-20 lg:py-24 px-4 sm:px-6 overflow-hidden">
          <div
            aria-hidden="true"
            className="pointer-events-none absolute -top-24 left-1/4 w-96 h-96 rounded-full bg-[#F5BD45]/15 blur-3xl"
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute bottom-0 right-1/4 w-96 h-96 rounded-full bg-[#75A947]/20 blur-3xl"
          />

          <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-10 items-center relative z-10">
            <motion.div
              initial={prefersReducedMotion ? false : { opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45 }}
              className="lg:col-span-6 space-y-6"
            >
              <GameBadge tone="gold">AI-Powered Clash Command Center</GameBadge>

              <h1 className="font-display text-4xl sm:text-5xl lg:text-[3.35rem] leading-[1.08] text-[#FFF9E8] coc-text-shadow">
                YOUR WAR. YOUR STRATEGY.{" "}
                <span className="text-[#FFD97D]">YOUR AI COMMANDER.</span>
              </h1>

              <p className="text-base sm:text-lg font-semibold text-[#E6F2D9] leading-relaxed max-w-xl">
                Enter the next generation of Clash of Clans strategy. Analyze enemy bases,
                collaborate with intelligent AI agents, discover personalized attack
                strategies, and build a stronger village with WARROOM AI.
              </p>

              <div className="flex flex-wrap items-center gap-3.5 pt-1">
                <Link to="/login">
                  <GameButton variant="gold" size="lg">
                    ENTER THE WAR ROOM <ArrowRight className="w-4 h-4" />
                  </GameButton>
                </Link>
                <GameButton
                  variant="green"
                  size="lg"
                  onClick={() => scrollToSection("features")}
                >
                  EXPLORE FEATURES <ChevronRight className="w-4 h-4" />
                </GameButton>
              </div>
            </motion.div>

            {/* Hero Tactical Command Center Visual */}
            <motion.div
              initial={prefersReducedMotion ? false : { opacity: 0, scale: 0.97 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.08 }}
              className="lg:col-span-6"
            >
              <div className="coc-forest-panel p-4 sm:p-5 relative overflow-hidden border-[#F5BD45]/50 shadow-[0_14px_40px_rgba(0,0,0,0.5)]">
                <div className="flex items-center justify-between gap-2 pb-3 border-b border-[#497A4A]/60">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-[#9FE062]" />
                    <span className="text-xs font-extrabold uppercase tracking-wider text-[#FFD97D]">
                      Tactical Command Preview
                    </span>
                  </div>
                  <span className="px-2 py-0.5 rounded-full bg-[#315B35] border border-[#9FE062]/50 text-[10px] font-black text-[#CBE4B6]">
                    4-Agent Pipeline
                  </span>
                </div>

                {/* Original SVG Tactical Village & Attack Vector Map */}
                <div className="mt-3 rounded-xl overflow-hidden border-2 border-[#5C3A23] bg-[#213F26] relative">
                  <svg viewBox="0 0 560 320" className="w-full h-auto block" role="img" aria-label="WARROOM AI tactical village map illustration">
                    <defs>
                      <radialGradient id="heroGlow" cx="50%" cy="50%" r="55%">
                        <stop offset="0%" stopColor="#F5BD45" stopOpacity="0.22" />
                        <stop offset="100%" stopColor="#1A3323" stopOpacity="0" />
                      </radialGradient>
                      <marker id="heroArrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                        <polygon points="0 0, 8 4, 0 8" fill="#F5BD45" />
                      </marker>
                      <marker id="heroArrowSky" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                        <polygon points="0 0, 8 4, 0 8" fill="#55B9E8" />
                      </marker>
                    </defs>
                    <rect width="560" height="320" fill="#234329" />
                    <rect width="560" height="320" fill="url(#heroGlow)" />
                    {/* Isometric base diamond */}
                    <polygon points="280,38 470,160 280,282 90,160" fill="#2E5634" stroke="#75A947" strokeWidth="2" strokeDasharray="6 4" />
                    <polygon points="280,78 408,160 280,242 152,160" fill="#3B683E" stroke="#C78C56" strokeWidth="3" />
                    {/* Core Town Hall */}
                    <rect x="256" y="136" width="48" height="48" rx="8" fill="#70452B" stroke="#FFD97D" strokeWidth="3" />
                    <text x="280" y="165" textAnchor="middle" fill="#FFD97D" fontSize="13" fontWeight="900">TH</text>
                    {/* Defense nodes */}
                    <circle cx="215" cy="145" r="14" fill="#D84B42" stroke="#FFF9E8" strokeWidth="2" />
                    <circle cx="345" cy="145" r="14" fill="#D84B42" stroke="#FFF9E8" strokeWidth="2" />
                    <circle cx="280" cy="102" r="13" fill="#B65BDF" stroke="#FFF9E8" strokeWidth="2" />
                    <circle cx="280" cy="218" r="13" fill="#55B9E8" stroke="#FFF9E8" strokeWidth="2" />
                    {/* Threat Ring */}
                    <circle cx="215" cy="145" r="34" fill="#D84B42" fillOpacity="0.14" stroke="#D84B42" strokeWidth="1.5" strokeDasharray="4 3" />
                    {/* Attack Vectors */}
                    <path d="M 105 215 Q 170 190 250 165" fill="none" stroke="#F5BD45" strokeWidth="3" markerEnd="url(#heroArrow)" />
                    <path d="M 380 82 Q 335 110 296 142" fill="none" stroke="#55B9E8" strokeWidth="3" strokeDasharray="6 4" markerEnd="url(#heroArrowSky)" />
                    {/* Step Markers */}
                    <circle cx="105" cy="215" r="12" fill="#F5BD45" stroke="#1C140D" strokeWidth="2" />
                    <text x="105" y="219" textAnchor="middle" fill="#1C140D" fontSize="11" fontWeight="900">1</text>
                    <circle cx="380" cy="82" r="12" fill="#55B9E8" stroke="#1C140D" strokeWidth="2" />
                    <text x="380" y="86" textAnchor="middle" fill="#1C140D" fontSize="11" fontWeight="900">2</text>
                  </svg>
                </div>

                {/* Floating Agent Insight Strip */}
                <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  <div className="coc-wood-panel p-2.5 flex items-center gap-2.5">
                    <div className="p-2 rounded-lg bg-[#1C3625] text-[#55B9E8]">
                      <Radar className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-[11px] font-black uppercase text-[#FFD97D]">Scout Intelligence</p>
                      <p className="text-xs font-bold text-[#F7EED7] truncate">Entry zones & threat clusters mapped</p>
                    </div>
                  </div>
                  <div className="coc-wood-panel p-2.5 flex items-center gap-2.5">
                    <div className="p-2 rounded-lg bg-[#1C3625] text-[#9FE062]">
                      <CheckCircle2 className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-[11px] font-black uppercase text-[#FFD97D]">Chief Reviewer</p>
                      <p className="text-xs font-bold text-[#F7EED7] truncate">Critiqued & approved battle blueprint</p>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </section>

        {/* SECTION 3: PRODUCT HIGHLIGHTS */}
        <section id="features" className="py-16 px-4 sm:px-6 bg-[#183121]/80 border-y-2 border-[#497A4A]/60">
          <div className="max-w-7xl mx-auto space-y-10">
            <div className="text-center max-w-2xl mx-auto space-y-2">
              <GameBadge tone="sky">Core Capabilities</GameBadge>
              <h2 className="font-display text-3xl sm:text-4xl text-[#FFD97D] coc-text-shadow">
                BUILT FOR EVERY PHASE OF CLAN WAR
              </h2>
              <p className="text-sm sm:text-base font-semibold text-[#CBE4B6]">
                Eight integrated modules connecting base vision, multi-agent debate, explainable blueprints, and village progression.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {FEATURES.map((feat) => {
                const Icon = feat.icon;
                return (
                  <div
                    key={feat.title}
                    className="coc-forest-panel p-5 space-y-3 transition-all duration-200 hover:-translate-y-1 hover:border-[#F5BD45] hover:shadow-[0_0_24px_rgba(245,189,69,0.22)]"
                  >
                    <div
                      className="w-11 h-11 rounded-xl flex items-center justify-center bg-[#14271B] border border-[#497A4A]"
                      style={{ color: feat.accent }}
                    >
                      <Icon className="w-5 h-5" />
                    </div>
                    <h3 className="font-display text-xl text-[#FFF9E8]">{feat.title}</h3>
                    <p className="text-xs sm:text-sm font-semibold text-[#CBE4B6] leading-relaxed">
                      {feat.desc}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* SECTION 4: HOW IT WORKS */}
        <section id="how-it-works" className="py-16 px-4 sm:px-6">
          <div className="max-w-7xl mx-auto space-y-10">
            <div className="text-center max-w-2xl mx-auto space-y-2">
              <GameBadge tone="gold">5-Step Tactical Workflow</GameBadge>
              <h2 className="font-display text-3xl sm:text-4xl text-[#FFD97D] coc-text-shadow">
                HOW WARROOM AI WORKS
              </h2>
              <p className="text-sm sm:text-base font-semibold text-[#E6F2D9]">
                From village setup to post-battle learning in five structured steps.
              </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-5 gap-4 relative">
              {WORKFLOW_STEPS.map((item, idx) => {
                const Icon = item.icon;
                return (
                  <div key={item.step} className="coc-wood-panel p-5 flex flex-col justify-between gap-3 relative">
                    <div className="space-y-2.5">
                      <div className="flex items-center justify-between">
                        <span className="px-2.5 py-0.5 rounded-full bg-[#352012] border border-[#FFD97D]/60 text-xs font-black text-[#FFD97D]">
                          STEP {item.step}
                        </span>
                        <Icon className="w-5 h-5 text-[#FFD97D]" />
                      </div>
                      <h3 className="font-display text-xl text-[#FFF9E8]">{item.title}</h3>
                      <p className="text-xs sm:text-sm font-semibold text-[#F7EED7] leading-relaxed">
                        {item.desc}
                      </p>
                    </div>
                    {idx < WORKFLOW_STEPS.length - 1 && (
                      <div className="hidden lg:flex items-center justify-end text-[#FFD97D]/80 pt-1">
                        <ArrowRight className="w-4 h-4" />
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* SECTION 5: MULTI-AGENT INTELLIGENCE */}
        <section id="agents" className="py-16 px-4 sm:px-6 bg-[#183121]/85 border-y-2 border-[#497A4A]/60">
          <div className="max-w-7xl mx-auto space-y-10">
            <div className="text-center max-w-2xl mx-auto space-y-2">
              <GameBadge tone="green">Collaborative AI Architecture</GameBadge>
              <h2 className="font-display text-3xl sm:text-4xl text-[#FFD97D] coc-text-shadow">
                MULTI-AGENT WAR ROOM INTELLIGENCE
              </h2>
              <p className="text-sm sm:text-base font-semibold text-[#CBE4B6]">
                Four specialized agents pass structured intelligence from scouting to critique to final commander sign-off.
              </p>
            </div>

            {/* Agent Collaboration Flow */}
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
              {AGENTS.map((agent) => {
                const Icon = agent.icon;
                return (
                  <div
                    key={agent.role}
                    className="coc-forest-panel p-5 flex flex-col justify-between gap-4 border-2"
                    style={{ borderColor: `${agent.color}88` }}
                  >
                    <div className="space-y-3">
                      <div className="flex items-center justify-between gap-2">
                        <div
                          className="p-2.5 rounded-xl bg-[#132519] border border-[#497A4A]"
                          style={{ color: agent.color }}
                        >
                          <Icon className="w-5 h-5" />
                        </div>
                        <span className="text-[11px] font-black uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-[#132519] text-[#E6F2D9]">
                          {agent.badge}
                        </span>
                      </div>
                      <h3 className="font-display text-2xl text-[#FFF9E8]">{agent.role}</h3>
                      <ul className="space-y-1.5 text-xs font-semibold text-[#CBE4B6]">
                        {agent.responsibilities.map((r) => (
                          <li key={r} className="flex items-start gap-2">
                            <span className="mt-1 w-1.5 h-1.5 rounded-full shrink-0" style={{ backgroundColor: agent.color }} />
                            <span>{r}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div className="pt-3 border-t border-[#497A4A]/60 text-xs font-extrabold" style={{ color: agent.color }}>
                      {agent.handoff}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Debate Loop Callout */}
            <div className="coc-parchment p-4 sm:p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <div className="flex items-start gap-3">
                <RefreshCw className="w-5 h-5 text-[#8C4D14] shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-display text-lg text-[#352012]">
                    Iterative Critic → Strategist Debate Loop
                  </h4>
                  <p className="text-xs sm:text-sm font-bold text-[#4A2E1A]">
                    If the Critic Agent flags a funnel gap or high-DPS trap risk, the plan loops back to the Battle Strategist for revision before the Chief Reviewer signs off.
                  </p>
                </div>
              </div>
              <Link to="/login" className="shrink-0">
                <GameButton variant="gold" size="sm">
                  Try Live War Room
                </GameButton>
              </Link>
            </div>
          </div>
        </section>

        {/* SECTION 6: USP HIGHLIGHTS */}
        <section id="about" className="py-16 px-4 sm:px-6">
          <div className="max-w-7xl mx-auto space-y-10">
            <div className="text-center max-w-2xl mx-auto space-y-2">
              <GameBadge tone="purple">Why WARROOM AI</GameBadge>
              <h2 className="font-display text-3xl sm:text-4xl text-[#FFD97D] coc-text-shadow">
                DESIGNED FOR TRANSPARENT TACTICAL MASTERY
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {USPS.map((usp) => {
                const Icon = usp.icon;
                return (
                  <div key={usp.title} className="coc-wood-panel p-6 space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-[#352012] text-[#FFD97D] text-[11px] font-black uppercase tracking-wider">
                        {usp.tag}
                      </span>
                      <Icon className="w-5 h-5 text-[#FFD97D]" />
                    </div>
                    <h3 className="font-display text-2xl text-[#FFF9E8]">{usp.title}</h3>
                    <p className="text-sm font-semibold text-[#F7EED7] leading-relaxed">{usp.desc}</p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* SECTION 7: FINAL CALL TO ACTION */}
        <section className="py-16 px-4 sm:px-6">
          <div className="max-w-5xl mx-auto coc-forest-panel p-8 sm:p-12 text-center space-y-5 border-[#F5BD45]">
            <GameBadge tone="gold">Command Ready</GameBadge>
            <h2 className="font-display text-3xl sm:text-5xl text-[#FFD97D] coc-text-shadow">
              READY TO COMMAND YOUR NEXT WAR?
            </h2>
            <p className="text-base sm:text-lg font-semibold text-[#E6F2D9] max-w-xl mx-auto">
              Stop guessing. Start strategizing. Let your AI War Room help you make smarter decisions.
            </p>
            <div className="pt-2">
              <Link to="/login">
                <GameButton variant="gold" size="lg">
                  LAUNCH WARROOM AI <ArrowRight className="w-4 h-4" />
                </GameButton>
              </Link>
            </div>
          </div>
        </section>
      </main>

      {/* SECTION 8: FOOTER */}
      <footer className="bg-[#14281B] border-t-2 border-[#497A4A] py-10 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <WarShieldCrest className="w-9 h-9" />
              <div>
                <p className="font-display text-lg text-[#FFD97D]">WARROOM AI</p>
                <p className="text-[10px] font-extrabold uppercase tracking-wider text-[#9FE062]">
                  Clash of Clans AI War Room
                </p>
              </div>
            </div>
            <p className="text-xs font-semibold text-[#CBE4B6] leading-relaxed max-w-sm">
              Multi-agent Clash of Clans strategy intelligence combining base vision analysis, collaborative AI critique, explainable blueprints, and village progression planning.
            </p>
          </div>

          <div className="space-y-2">
            <h4 className="font-display text-base text-[#FFD97D]">Navigation</h4>
            <ul className="space-y-1.5 text-xs font-bold text-[#E6F2D9]">
              <li>
                <button onClick={() => scrollToSection("home")} className="hover:text-[#FFD97D]">
                  Home
                </button>
              </li>
              <li>
                <button onClick={() => scrollToSection("features")} className="hover:text-[#FFD97D]">
                  Features
                </button>
              </li>
              <li>
                <button onClick={() => scrollToSection("how-it-works")} className="hover:text-[#FFD97D]">
                  How It Works
                </button>
              </li>
              <li>
                <Link to="/login" className="hover:text-[#FFD97D]">
                  Login / Enter War Room
                </Link>
              </li>
            </ul>
          </div>

          <div className="space-y-2">
            <h4 className="font-display text-base text-[#FFD97D]">Core Modules</h4>
            <ul className="space-y-1.5 text-xs font-bold text-[#CBE4B6]">
              <li>
                <button onClick={() => scrollToSection("agents")} className="hover:text-[#FFD97D]">
                  Multi-Agent War Room
                </button>
              </li>
              <li>
                <button onClick={() => scrollToSection("about")} className="hover:text-[#FFD97D]">
                  Explainable AI & Blueprints
                </button>
              </li>
              <li>OpenCV + FastAPI + React + WebSockets</li>
            </ul>
          </div>
        </div>

        <div className="max-w-7xl mx-auto mt-8 pt-5 border-t border-[#497A4A]/50 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs font-bold text-[#9FC29F]">
          <p>© {CURRENT_YEAR} WARROOM AI — Clash of Clans AI War Room.</p>
          <p>Built with React, FastAPI, LangGraph Multi-Agent Orchestration & OpenCV.</p>
        </div>
      </footer>
    </div>
  );
}
