import React from "react";
import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle2, AlertTriangle, Info, Sparkles, X } from "lucide-react";
import { useApp } from "../../context/AppContext";

export function ToastContainer() {
  const { toasts, dismissToast } = useApp();

  const iconMap = {
    gold: <Sparkles className="w-4 h-4 text-[#F5BD45]" />,
    green: <CheckCircle2 className="w-4 h-4 text-[#9FE062]" />,
    red: <AlertTriangle className="w-4 h-4 text-[#FF8C84]" />,
    sky: <Info className="w-4 h-4 text-[#55B9E8]" />,
  };

  return (
    <div role="region" aria-label="Notifications" aria-live="polite" className="fixed bottom-4 left-4 z-[60] flex flex-col gap-2 max-w-sm w-[calc(100vw-2rem)] pointer-events-none">
      <AnimatePresence>
        {toasts.map((toast) => (
          <motion.div
            key={toast.id}
            initial={{ opacity: 0, x: -24, scale: 0.95 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: -20, scale: 0.94 }}
            role="status"
            className="pointer-events-auto coc-wood-panel p-3.5 flex items-start gap-3 shadow-2xl"
          >
            <div className="mt-0.5 p-1.5 rounded-lg bg-[#2A180D] border border-[#A66B3D]/60">
              {iconMap[toast.tone] || iconMap.gold}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-extrabold text-[#FFD97D]">{toast.title}</p>
              <p className="text-xs font-semibold text-[#F7EED7] mt-0.5">{toast.message}</p>
            </div>
            <button
              onClick={() => dismissToast(toast.id)}
              className="text-[#E3C8A8] hover:text-white p-1"
              aria-label="Dismiss notification"
            >
              <X className="w-4 h-4" />
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
