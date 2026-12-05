import React from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronRight, Sparkles, X } from "lucide-react";
import { Link } from "react-router-dom";

export function GamePanel({ children, variant = "forest", className = "", ...props }) {
  const styles = {
    wood: "coc-wood-panel",
    forest: "coc-forest-panel",
    stone: "coc-stone-panel",
    parchment: "coc-parchment",
  };
  return (
    <div className={`${styles[variant] || styles.forest} p-4 sm:p-5 ${className}`} {...props}>
      {children}
    </div>
  );
}

export function GameButton({
  children,
  variant = "gold",
  size = "md",
  className = "",
  disabled = false,
  ...props
}) {
  const variants = {
    gold: "coc-btn-gold",
    green: "coc-btn-green",
    stone: "coc-btn-stone",
    red: "coc-btn-red",
    wood: "coc-btn-wood",
  };
  const sizes = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-4 py-2.5 text-sm",
    lg: "px-6 py-3 text-base",
  };
  return (
    <button
      type="button"
      disabled={disabled}
      className={`coc-btn ${variants[variant]} ${sizes[size]} ${
        disabled ? "opacity-50 cursor-not-allowed active:translate-y-0" : ""
      } ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}

export function GameBadge({ children, tone = "gold", className = "" }) {
  const tones = {
    gold: "bg-[#F5BD45]/20 text-[#FFD97D] border-[#F5BD45]/60",
    green: "bg-[#75A947]/25 text-[#BEF28B] border-[#75A947]/60",
    red: "bg-[#D84B42]/25 text-[#FFB4AF] border-[#D84B42]/60",
    sky: "bg-[#55B9E8]/20 text-[#9BE2FF] border-[#55B9E8]/60",
    elixir: "bg-[#B65BDF]/25 text-[#ECC3FF] border-[#B65BDF]/60",
    stone: "bg-[#85898B]/25 text-[#E4E7E8] border-[#85898B]/60",
    dark: "bg-[#1A2D20] text-[#E6E0C8] border-[#4B7553]",
  };
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-extrabold uppercase tracking-wider border ${
        tones[tone] || tones.gold
      } ${className}`}
    >
      {children}
    </span>
  );
}

export function ProgressBar({ value = 0, max = 100, tone = "gold", height = "h-3", showLabel = false, label = "Progress" }) {
  const pct = Math.min(100, Math.max(0, Math.round((value / max) * 100)));
  const fills = {
    gold: "from-[#FFE27A] to-[#D9961E]",
    green: "from-[#9FE062] to-[#558A2C]",
    elixir: "from-[#DA90FF] to-[#8F35B8]",
    sky: "from-[#8BE0FF] to-[#2F90C4]",
    red: "from-[#FF8179] to-[#B83229]",
  };
  return (
    <div className="w-full">
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
        className={`w-full ${height} rounded-full bg-[#132419] border border-[#3E6444] p-[2px] overflow-hidden shadow-coc-inset`}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
          className={`h-full rounded-full bg-gradient-to-b ${fills[tone] || fills.gold}`}
        />
      </div>
      {showLabel && (
        <div className="flex justify-between text-[11px] font-bold text-[#D9D2B8] mt-1">
          <span>{value} / {max}</span>
          <span>{pct}%</span>
        </div>
      )}
    </div>
  );
}

export function PageHeader({ breadcrumbs = [], title, subtitle, badge, actions }) {
  return (
    <div className="mb-6 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
      <div>
        {breadcrumbs.length > 0 && (
          <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-xs font-bold text-[#CBE4B6] mb-1.5">
            {breadcrumbs.map((bc, idx) => (
              <React.Fragment key={idx}>
                {idx > 0 && <ChevronRight className="w-3.5 h-3.5 opacity-60" />}
                {bc.to ? (
                  <Link to={bc.to} className="hover:text-[#F5BD45] transition-colors">
                    {bc.label}
                  </Link>
                ) : (
                  <span className="text-[#F5BD45]">{bc.label}</span>
                )}
              </React.Fragment>
            ))}
          </nav>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="font-display text-2xl sm:text-3xl text-[#FFF9E8] coc-text-shadow">
            {title}
          </h1>
          {badge && (
            <GameBadge tone={badge.tone || "sky"}>
              <Sparkles className="w-3 h-3" />
              {badge.label}
            </GameBadge>
          )}
        </div>
        {subtitle && (
          <p className="text-sm text-[#D7E8CA] mt-1 max-w-3xl font-semibold">
            {subtitle}
          </p>
        )}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
    </div>
  );
}

export function GameModal({ open, onClose, title, children, maxWidth = "max-w-2xl" }) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/65 backdrop-blur-sm"
          onClick={onClose}
          onKeyDown={(e) => e.key === "Escape" && onClose()}
        >
          <motion.div
            initial={{ scale: 0.92, y: 16, opacity: 0 }}
            animate={{ scale: 1, y: 0, opacity: 1 }}
            exit={{ scale: 0.94, y: 12, opacity: 0 }}
            transition={{ type: "spring", stiffness: 320, damping: 26 }}
            role="dialog"
            aria-modal="true"
            aria-label={title}
            className={`w-full ${maxWidth} coc-wood-panel p-5 max-h-[90vh] overflow-y-auto`}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between gap-3 pb-3 mb-4 border-b border-[#A66B3D]/60">
              <h2 className="font-display text-xl sm:text-2xl text-[#FFD97D] coc-text-shadow">
                {title}
              </h2>
              <button
                onClick={onClose}
                className="p-1.5 rounded-lg bg-[#4A2B18] hover:bg-[#D84B42] text-[#FFF9E8] transition-colors"
                aria-label="Close modal"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
