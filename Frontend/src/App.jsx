import React, { Suspense, lazy } from "react";
import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AppProvider, useApp } from "./context/AppContext";
import { GameLayout } from "./components/layout/GameLayout";
import { ToastContainer } from "./components/common/ToastContainer";

const LandingPage = lazy(() => import("./pages/LandingPage"));
const LoginPage = lazy(() => import("./pages/LoginPage"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const BaseAnalysis = lazy(() => import("./pages/BaseAnalysis"));
const AttackStrategy = lazy(() => import("./pages/AttackStrategy"));
const AttackBlueprint = lazy(() => import("./pages/AttackBlueprint"));
const BattleCompanionPage = lazy(() => import("./pages/BattleCompanionPage"));
const AttackProgress = lazy(() => import("./pages/AttackProgress"));
const WarRoom = lazy(() => import("./pages/WarRoom"));
const LiveWarRoom = lazy(() => import("./pages/LiveWarRoom"));
const ExplainableAI = lazy(() => import("./pages/ExplainableAI"));
const Performance = lazy(() => import("./pages/Performance"));
const BehaviorAnalysis = lazy(() => import("./pages/BehaviorAnalysis"));
const AdaptiveRecommendations = lazy(() => import("./pages/AdaptiveRecommendations"));
const AttackHistory = lazy(() => import("./pages/AttackHistory"));
const VillageProgression = lazy(() => import("./pages/VillageProgression"));
const UpgradeAdvisor = lazy(() => import("./pages/UpgradeAdvisor"));
const UpgradePlanner = lazy(() => import("./pages/UpgradePlanner"));
const PlayerProfile = lazy(() => import("./pages/ProfileSettings").then((m) => ({ default: m.PlayerProfile })));
const SettingsPage = lazy(() => import("./pages/ProfileSettings").then((m) => ({ default: m.SettingsPage })));

function PageFallback() {
  return (
    <div role="status" aria-live="polite" className="min-h-[40vh] flex items-center justify-center text-[#FFD97D] font-display text-xl">
      Loading...
    </div>
  );
}

function RequireAuth({ children }) {
  const { isAuthenticated, authChecked } = useApp();
  const location = useLocation();

  if (!authChecked) {
    return (
      <div role="status" aria-live="polite" className="min-h-screen bg-coc-meadow flex items-center justify-center text-[#FFD97D] font-display text-2xl">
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
        <Suspense fallback={<PageFallback />}>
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
        </Suspense>
        <ToastContainer />
      </BrowserRouter>
    </AppProvider>
  );
}
