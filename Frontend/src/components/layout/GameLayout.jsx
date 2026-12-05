import React, { useState } from "react";
import { NavLink, Link, useLocation, useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import {
  Crown,
  Radar,
  Swords,
  Map,
  Bot,
  ListChecks,
  Cpu,
  Activity,
  Lightbulb,
  BarChart3,
  Brain,
  RefreshCw,
  History,
  Castle,
  ArrowUpCircle,
  CalendarClock,
  Settings,
  UserCircle,
  Bell,
  Menu,
  X,
  PanelLeftClose,
  PanelLeftOpen,
  Sparkles,
  LogOut,
} from "lucide-react";
import { useApp } from "../../context/AppContext";
import { ResourceIcon, WarShieldCrest } from "../game-ui/ClashIcons";
import { BattleCompanionPopup } from "../companion/BattleCompanionPopup";
import { ToastContainer } from "../common/ToastContainer";

const NAV_GROUPS = [
  {
    title: "Command",
    items: [
      { label: "Kingdom Dashboard", to: "/dashboard", icon: Crown },
    ],
  },
  {
    title: "Battle Command",
    items: [
      { label: "Enemy Base Analysis", to: "/battle/base-analysis", icon: Radar },
      { label: "Personalized Strategy", to: "/battle/strategy", icon: Swords },
      { label: "Attack Blueprints", to: "/battle/blueprint", icon: Map },
      { label: "Battle Companion", to: "/battle/companion", icon: Bot },
      { label: "Attack Progress", to: "/battle/progress", icon: ListChecks },
    ],
  },
  {
    title: "AI War Room",
    items: [
      { label: "Multi-Agent War Room", to: "/war-room/agents", icon: Cpu },
      { label: "Live War Room Control", to: "/war-room/live", icon: Activity },
      { label: "Explainable AI", to: "/war-room/explainable", icon: Lightbulb },
    ],
  },
  {
    title: "Player Intelligence",
    items: [
      { label: "Performance Dashboard", to: "/intelligence/performance", icon: BarChart3 },
      { label: "Behavior Analysis", to: "/intelligence/behavior", icon: Brain },
      { label: "Adaptive AI Loop", to: "/intelligence/adaptive", icon: RefreshCw },
      { label: "Attack History", to: "/intelligence/history", icon: History },
    ],
  },
  {
    title: "Village Management",
    items: [
      { label: "Village Progression", to: "/village/progression", icon: Castle },
      { label: "Upgrade Priority Advisor", to: "/village/advisor", icon: ArrowUpCircle },
      { label: "Upgrade Schedule Planner", to: "/village/planner", icon: CalendarClock },
    ],
  },
];

function formatCompact(n) {
  if (n >= 1000000) return `${(n / 1000000).toFixed(1)}M`;
  if (n >= 1000) return `${(n / 1000).toFixed(0)}K`;
  return String(n);
}

export function GameLayout({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const {
    player,
    notifications,
    unreadCount,
    markAllNotificationsRead,
    companionOpen,
    setCompanionOpen,
    setCompanionMinimized,
    warRoomStatus,
    backendStatus,
    logout,
  } = useApp();

  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);

  const renderNavLinks = (isCollapsed = false, onNavigate) => (
    <nav aria-label="Primary" className="space-y-4">
      {NAV_GROUPS.map((group) => (
        <div key={group.title}>
          {!isCollapsed && (
            <p className="px-3 mb-1.5 text-[10px] font-black uppercase tracking-widest text-[#F5BD45]/80">
              {group.title}
            </p>
          )}
          <div className="space-y-1">
            {group.items.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  onClick={onNavigate}
                  title={isCollapsed ? item.label : undefined}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2 rounded-xl font-bold text-sm transition-all ${
                      isActive
                        ? "bg-gradient-to-r from-[#F5BD45] to-[#DF9E28] text-[#352012] shadow-coc-gold font-extrabold"
                        : "text-[#E6F2D9] hover:bg-[#315B35] hover:text-[#FFD97D]"
                    } ${isCollapsed ? "justify-center px-2" : ""}`
                  }
                >
                  <Icon className="w-4 h-4 shrink-0" aria-hidden="true" />
                  {!isCollapsed && <span className="truncate">{item.label}</span>}
                </NavLink>
              );
            })}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="min-h-screen flex bg-coc-meadow text-[#FFF9E8]">
      <a href="#main-content" className="skip-link">Skip to main content</a>
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:flex flex-col shrink-0 bg-[#1B3424] border-r-4 border-[#5C3A23] shadow-2xl transition-all duration-200 ${
          collapsed ? "w-[76px]" : "w-[264px]"
        }`}
      >
        {/* Sidebar Brand */}
        <div className="h-16 px-3 flex items-center justify-between border-b-2 border-[#315B35] bg-[#162B1E]">
          <Link to="/" className="flex items-center gap-2.5 min-w-0">
            <WarShieldCrest className="w-9 h-9 shrink-0" />
            {!collapsed && (
              <div className="min-w-0">
                <span className="font-display text-lg text-[#F5BD45] tracking-wide block leading-none">
                  WARROOM AI
                </span>
                <span className="text-[10px] font-extrabold uppercase tracking-widest text-[#9ED17C]">
                  Clash Strategist
                </span>
              </div>
            )}
          </Link>
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="p-1.5 rounded-lg bg-[#274A33] hover:bg-[#315B35] text-[#D7E8CA]"
            title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
          </button>
        </div>

        {/* Navigation Links */}
        <div className="flex-1 overflow-y-auto px-2.5 py-4">
          {renderNavLinks(collapsed)}
        </div>

        {/* Bottom Profile & Settings */}
        <div className="p-2.5 border-t-2 border-[#315B35] bg-[#162B1E] space-y-1">
          <NavLink
            to="/profile"
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-xl font-bold text-sm transition-all ${
                isActive
                  ? "bg-[#F5BD45] text-[#352012] font-extrabold"
                  : "text-[#E6F2D9] hover:bg-[#315B35]"
              } ${collapsed ? "justify-center px-2" : ""}`
            }
          >
            <UserCircle className="w-4 h-4 shrink-0" />
            {!collapsed && <span>Player Profile</span>}
          </NavLink>
          <NavLink
            to="/settings"
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-xl font-bold text-sm transition-all ${
                isActive
                  ? "bg-[#F5BD45] text-[#352012] font-extrabold"
                  : "text-[#E6F2D9] hover:bg-[#315B35]"
              } ${collapsed ? "justify-center px-2" : ""}`
            }
          >
            <Settings className="w-4 h-4 shrink-0" />
            {!collapsed && <span>Settings</span>}
          </NavLink>
        </div>
      </aside>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            role="dialog"
            aria-modal="true"
            aria-label="Navigation menu"
            className="fixed inset-0 z-50 lg:hidden bg-black/65 backdrop-blur-sm flex"
            onClick={() => setMobileOpen(false)}
          >
            <motion.div
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: "spring", damping: 28, stiffness: 280 }}
              className="w-[275px] h-full bg-[#1B3424] border-r-4 border-[#5C3A23] flex flex-col"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="h-16 px-4 flex items-center justify-between border-b-2 border-[#315B35] bg-[#162B1E]">
                <div className="flex items-center gap-2.5">
                  <WarShieldCrest className="w-8 h-8" />
                  <span className="font-display text-lg text-[#F5BD45]">WARROOM AI</span>
                </div>
                <button
                  onClick={() => setMobileOpen(false)}
                  className="p-1.5 rounded-lg bg-[#274A33] text-white"
                  aria-label="Close drawer"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="flex-1 overflow-y-auto px-3 py-4">
                {renderNavLinks(false, () => setMobileOpen(false))}
              </div>
              <div className="p-3 border-t-2 border-[#315B35] bg-[#162B1E] space-y-1">
                <NavLink
                  to="/profile"
                  onClick={() => setMobileOpen(false)}
                  className="flex items-center gap-3 px-3 py-2 rounded-xl font-bold text-sm text-[#E6F2D9] hover:bg-[#315B35]"
                >
                  <UserCircle className="w-4 h-4" />
                  <span>Player Profile</span>
                </NavLink>
                <NavLink
                  to="/settings"
                  onClick={() => setMobileOpen(false)}
                  className="flex items-center gap-3 px-3 py-2 rounded-xl font-bold text-sm text-[#E6F2D9] hover:bg-[#315B35]"
                >
                  <Settings className="w-4 h-4" />
                  <span>Settings</span>
                </NavLink>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Global Top Header */}
        <header className="sticky top-0 z-30 h-16 px-3 sm:px-6 bg-[#1B3424]/95 backdrop-blur-md border-b-4 border-[#5C3A23] flex items-center justify-between gap-3 shadow-lg">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-xl bg-[#274A33] border border-[#497A4A] text-[#FFF9E8]"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <Link to="/" className="lg:hidden flex items-center gap-2">
              <WarShieldCrest className="w-7 h-7" />
              <span className="font-display text-base text-[#F5BD45]">WARROOM AI</span>
            </Link>

            {/* Player Tag & TH Pill */}
            <Link
              to="/profile"
              className="hidden sm:flex items-center gap-2.5 px-3 py-1.5 rounded-xl bg-[#254731] border border-[#497A4A] hover:border-[#F5BD45] transition-colors"
            >
              <span className="px-2 py-0.5 rounded-md bg-[#F5BD45] text-[#352012] text-xs font-black">
                TH {player.townHall}
              </span>
              <div className="leading-tight">
                <p className="text-xs font-extrabold text-[#FFF9E8]">{player.name}</p>
                <p className="text-[10px] font-bold text-[#B3D69A]">{player.clanName}</p>
              </div>
            </Link>

            {/* Live War Room Pill */}
            <Link
              to="/war-room/live"
              className="hidden xl:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#15281C] border border-[#3E6444] text-[11px] font-extrabold text-[#CBE4B6] hover:border-[#F5BD45]"
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  warRoomStatus === "Running"
                    ? "bg-[#9FE062] animate-pulse"
                    : warRoomStatus === "Paused"
                    ? "bg-[#F5BD45]"
                    : "bg-[#85898B]"
                }`}
              />
              War Room: {warRoomStatus} ({backendStatus === "online" ? "Live" : "Demo"})
            </Link>
          </div>

          {/* Right Resource Indicators & Actions */}
          <div className="flex items-center gap-2 sm:gap-3">
            {/* Resources */}
            <div className="hidden md:flex items-center gap-2">
              <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-[#15281C] border border-[#B77B25]/70">
                <ResourceIcon type="gold" className="w-4 h-4" />
                <span className="text-xs font-black text-[#FFD97D]">
                  {formatCompact(player.resources.gold)}
                </span>
              </div>
              <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-[#15281C] border border-[#B65BDF]/70">
                <ResourceIcon type="elixir" className="w-4 h-4" />
                <span className="text-xs font-black text-[#ECC3FF]">
                  {formatCompact(player.resources.elixir)}
                </span>
              </div>
              <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-[#15281C] border border-[#9E5293]/80">
                <ResourceIcon type="darkElixir" className="w-4 h-4" />
                <span className="text-xs font-black text-[#E8BBE1]">
                  {formatCompact(player.resources.darkElixir)}
                </span>
              </div>
            </div>

            {/* Companion Quick Toggle */}
            <button
              onClick={() => {
                if (!companionOpen) {
                  setCompanionOpen(true);
                  setCompanionMinimized(false);
                  window.dispatchEvent(new CustomEvent("warroom:popout-companion"));
                } else {
                  setCompanionOpen(false);
                }
              }}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-extrabold border-2 transition-all ${
                companionOpen
                  ? "bg-[#F5BD45] text-[#352012] border-[#FFEAA0]"
                  : "bg-[#274A33] text-[#FFD97D] border-[#F5BD45]/60 hover:bg-[#315B35]"
              }`}
              title="Toggle Floating Battle Companion"
            >
              <Bot className="w-4 h-4" />
              <span className="hidden sm:inline">Companion</span>
            </button>

            {/* Notifications Bell */}
            <div className="relative">
              <button
                onClick={() => setNotifOpen((o) => !o)}
                className="relative p-2 rounded-xl bg-[#274A33] border border-[#497A4A] hover:border-[#F5BD45] text-[#FFF9E8]"
                aria-label="Notifications"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-[#D84B42] text-[10px] font-black flex items-center justify-center border border-white">
                    {unreadCount}
                  </span>
                )}
              </button>

              <AnimatePresence>
                {notifOpen && (
                  <motion.div
                    initial={{ opacity: 0, y: 8, scale: 0.96 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 6, scale: 0.96 }}
                    className="absolute right-0 mt-2 w-80 coc-wood-panel p-3.5 z-50"
                  >
                    <div className="flex items-center justify-between pb-2 mb-2 border-b border-[#A66B3D]/50">
                      <span className="font-display text-sm text-[#FFD97D] flex items-center gap-1.5">
                        <Sparkles className="w-4 h-4" /> War Alerts
                      </span>
                      <button
                        onClick={markAllNotificationsRead}
                        className="text-[11px] font-extrabold text-[#9BE2FF] hover:underline"
                      >
                        Mark all read
                      </button>
                    </div>
                    <div className="space-y-2 max-h-64 overflow-y-auto">
                      {notifications.map((n) => (
                        <Link
                          key={n.id}
                          to={n.link}
                          onClick={() => setNotifOpen(false)}
                          className={`block p-2.5 rounded-xl border transition-colors ${
                            n.read
                              ? "bg-[#4A2B18]/60 border-[#7C4E32]"
                              : "bg-[#653B22] border-[#F5BD45]/70"
                          } hover:border-[#F5BD45]`}
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-xs font-extrabold text-[#FFD97D]">{n.title}</span>
                            <span className="text-[10px] font-bold text-[#D9C7B2]">{n.time}</span>
                          </div>
                          <p className="text-xs text-[#FFF9E8]/90 mt-0.5 font-semibold">{n.message}</p>
                        </Link>
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* Logout Button */}
            <button
              type="button"
              onClick={() => {
                logout();
                navigate("/login");
              }}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl bg-[#274A33] border border-[#497A4A] hover:border-[#D84B42] hover:text-[#FFB4AF] text-xs font-extrabold text-[#E6F2D9] transition-colors"
              title="Sign Out"
            >
              <LogOut className="w-4 h-4" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </header>

        {/* Page Main Body with subtle route transition */}
        <main id="main-content" tabIndex={-1} className="flex-1 focus:outline-none p-4 sm:p-6 lg:p-7 max-w-[1440px] w-full mx-auto">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.22 }}
          >
            {children}
          </motion.div>
        </main>
      </div>

      {/* Floating Battle Companion & Toast Stack */}
      <BattleCompanionPopup />
      <ToastContainer />
    </div>
  );
}
