import React from "react";
import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AppProvider, useApp } from "./context/AppContext";
import { GameLayout } from "./components/layout/GameLayout";
import { ToastContainer } from "./components/common/ToastContainer";

import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import Dashboard from "./pages/Dashboard";
import BaseAnalysis from "./pages/BaseAnalysis";
import AttackStrategy from "./pages/AttackStrategy";
import AttackBlueprint from "./pages/AttackBlueprint";
import BattleCompanionPage from "./pages/BattleCompanionPage";
import AttackProgress from "./pages/AttackProgress";
import WarRoom from "./pages/WarRoom";
import LiveWarRoom from "./pages/LiveWarRoom";
import ExplainableAI from "./pages/ExplainableAI";
import Performance from "./pages/Performance";
import BehaviorAnalysis from "./pages/BehaviorAnalysis";
import AdaptiveRecommendations from "./pages/AdaptiveRecommendations";
import AttackHistory from "./pages/AttackHistory";
import VillageProgression from "./pages/VillageProgression";
import UpgradeAdvisor from "./pages/UpgradeAdvisor";
import UpgradePlanner from "./pages/UpgradePlanner";
import { PlayerProfile, SettingsPage } from "./pages/ProfileSettings";

function RequireAuth({ children }) {
  const { isAuthenticated, authChecked } = useApp();
  const location = useLocation();

  if (!authChecked) {
    return (
      <div className="min-h-screen bg-coc-meadow flex items-center justify-center text-[#FFD97D] font-display text-2xl">
        Loading War Room...
      </div>
    );
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }
  return children;
}

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Pages */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />

          {/* Authenticated Command Center Routes */}
          <Route
            path="/*"
            element={
              <RequireAuth>
                <GameLayout>
                  <Routes>
                    <Route path="/dashboard" element={<Dashboard />} />

                    {/* Battle Command */}
                    <Route path="/battle/base-analysis" element={<BaseAnalysis />} />
                    <Route path="/battle/strategy" element={<AttackStrategy />} />
                    <Route path="/battle/blueprint" element={<AttackBlueprint />} />
                    <Route path="/battle/companion" element={<BattleCompanionPage />} />
                    <Route path="/battle/progress" element={<AttackProgress />} />

                    {/* AI War Room */}
                    <Route path="/war-room/agents" element={<WarRoom />} />
                    <Route path="/war-room/live" element={<LiveWarRoom />} />
                    <Route path="/war-room/explainable" element={<ExplainableAI />} />

                    {/* Player Intelligence */}
                    <Route path="/intelligence/performance" element={<Performance />} />
                    <Route path="/intelligence/behavior" element={<BehaviorAnalysis />} />
                    <Route path="/intelligence/adaptive" element={<AdaptiveRecommendations />} />
                    <Route path="/intelligence/history" element={<AttackHistory />} />

                    {/* Village Management */}
                    <Route path="/village/progression" element={<VillageProgression />} />
                    <Route path="/village/advisor" element={<UpgradeAdvisor />} />
                    <Route path="/village/planner" element={<UpgradePlanner />} />

                    {/* Profile & Settings */}
                    <Route path="/profile" element={<PlayerProfile />} />
                    <Route path="/settings" element={<SettingsPage />} />

                    <Route path="*" element={<Navigate to="/dashboard" replace />} />
                  </Routes>
                </GameLayout>
              </RequireAuth>
            }
          />
        </Routes>
        <ToastContainer />
      </BrowserRouter>
    </AppProvider>
  );
}
