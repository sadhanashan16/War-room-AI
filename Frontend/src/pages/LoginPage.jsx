import React, { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import {
  Eye,
  EyeOff,
  Lock,
  Mail,
  User,
  AlertCircle,
  ArrowLeft,
  Loader2,
  ShieldCheck,
  Swords,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { WarShieldCrest } from "../components/game-ui/ClashIcons";
import { GameButton, GameBadge } from "../components/game-ui/GameUI";

export default function LoginPage() {
  const { isAuthenticated, authChecked, loginWithCredentials, registerAccount } = useApp();
  const navigate = useNavigate();
  const location = useLocation();
  const prefersReducedMotion = useReducedMotion();

  const [mode, setMode] = useState("login"); // login | register
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);

  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  const redirectTo = location.state?.from || "/dashboard";

  if (authChecked && isAuthenticated) {
    return <Navigate to={redirectTo} replace />;
  }

  const validate = () => {
    if (!email.trim()) return "Please enter your email address.";
    if (mode === "register") {
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
        return "Please enter a valid email address.";
      }
      if (!username.trim() || !/^[A-Za-z0-9_.-]{3,50}$/.test(username.trim())) {
        return "Username must be 3–50 characters using letters, numbers, '.', '_', or '-'.";
      }
      if (!password || password.length < 8) {
        return "Password must be at least 8 characters long.";
      }
      if (!/[A-Za-z]/.test(password) || !/\d/.test(password)) {
        return "Password must include both letters and numbers.";
      }
    } else if (!password || password.length < 6) {
      return "Password must be at least 6 characters.";
    }
    return "";
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setErrorMsg("");

    const validationError = validate();
    if (validationError) {
      setErrorMsg(validationError);
      return;
    }

    setSubmitting(true);
    try {
      if (mode === "login") {
        await loginWithCredentials({
          identifier: email.trim(),
          password,
          remember: rememberMe,
        });
      } else {
        await registerAccount({
          email: email.trim(),
          username: username.trim(),
          password,
          fullName: fullName.trim() || username.trim(),
          remember: rememberMe,
        });
      }
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setErrorMsg(err?.message || "Authentication failed. Please check your credentials.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-coc-meadow text-[#FFF9E8] flex flex-col">
      {/* Top minimal return bar */}
      <div className="max-w-7xl w-full mx-auto px-4 sm:px-6 pt-5 flex items-center justify-between">
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-xs sm:text-sm font-extrabold text-[#E6F2D9] hover:text-[#FFD97D] transition-colors"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Home
        </Link>
        <GameBadge tone="gold">Secure JWT Session</GameBadge>
      </div>

      {/* Main 2-column layout */}
      <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8 lg:py-12 grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
        {/* LEFT COLUMN */}
        <motion.div
          initial={prefersReducedMotion ? false : { opacity: 0, x: -16 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.4 }}
          className="lg:col-span-6 space-y-6"
        >
          <div className="flex items-center gap-3">
            <WarShieldCrest className="w-12 h-12" />
            <div>
              <span className="block font-display text-2xl text-[#FFD97D] coc-text-shadow">
                WARROOM AI
              </span>
              <span className="block text-[11px] font-extrabold uppercase tracking-[0.2em] text-[#9FE062]">
                CLASH STRATEGIST
              </span>
            </div>
          </div>

          <div className="space-y-3">
            <h1 className="font-display text-4xl sm:text-5xl text-[#FFF9E8] coc-text-shadow leading-tight">
              WELCOME BACK, <span className="text-[#FFD97D]">CHIEF.</span>
            </h1>
            <p className="text-base sm:text-lg font-bold text-[#E6F2D9]">
              Your battlefield intelligence is waiting.
            </p>
          </div>

          {/* Clash-inspired Village Command Illustration */}
          <div className="coc-forest-panel p-4 border-[#F5BD45]/45 relative overflow-hidden">
            <svg viewBox="0 0 520 230" className="w-full h-auto block rounded-xl bg-[#203D2B]" role="img" aria-label="War Room tactical command illustration">
              <defs>
                <radialGradient id="loginGlow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#F5BD45" stopOpacity="0.25" />
                  <stop offset="100%" stopColor="#203D2B" stopOpacity="0" />
                </radialGradient>
              </defs>
              <rect width="520" height="230" fill="#1E3A28" />
              <rect width="520" height="230" fill="url(#loginGlow)" />
              <polygon points="260,26 420,115 260,204 100,115" fill="#2D5533" stroke="#75A947" strokeWidth="2" strokeDasharray="5 4" />
              <polygon points="260,56 365,115 260,174 155,115" fill="#39663D" stroke="#C78C56" strokeWidth="2.5" />
              <rect x="238" y="93" width="44" height="44" rx="8" fill="#70452B" stroke="#FFD97D" strokeWidth="2.5" />
              <text x="260" y="120" textAnchor="middle" fill="#FFD97D" fontSize="13" fontWeight="900">WAR</text>
              <circle cx="190" cy="115" r="11" fill="#D84B42" stroke="#FFF9E8" strokeWidth="2" />
              <circle cx="330" cy="115" r="11" fill="#55B9E8" stroke="#FFF9E8" strokeWidth="2" />
              <path d="M 115 162 Q 180 138 232 122" fill="none" stroke="#F5BD45" strokeWidth="3" />
              <path d="M 395 72 Q 335 90 286 108" fill="none" stroke="#9FE062" strokeWidth="2.5" strokeDasharray="5 3" />
            </svg>

            <div className="mt-3 flex items-center justify-between gap-2 text-xs font-extrabold text-[#CBE4B6]">
              <span className="inline-flex items-center gap-1.5">
                <Swords className="w-4 h-4 text-[#FFD97D]" />
                Scout • Strategist • Critic • Chief Reviewer
              </span>
              <span className="inline-flex items-center gap-1 text-[#9FE062]">
                <ShieldCheck className="w-4 h-4" /> Ready
              </span>
            </div>
          </div>

          <p className="text-xs sm:text-sm font-extrabold uppercase tracking-wider text-[#FFD97D]">
            &ldquo;Scout smarter. Debate every move. Claim the 3-Star.&rdquo;
          </p>
        </motion.div>

        {/* RIGHT COLUMN: LOGIN CARD */}
        <motion.div
          initial={prefersReducedMotion ? false : { opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.06 }}
          className="lg:col-span-6"
        >
          <div className="coc-wood-panel p-6 sm:p-8 max-w-md w-full mx-auto space-y-6 border-[#F5BD45]/70">
            <div className="space-y-1.5">
              <h2 className="font-display text-3xl text-[#FFD97D] coc-text-shadow">
                {mode === "login" ? "ENTER THE WAR ROOM" : "CREATE COMMAND ACCOUNT"}
              </h2>
              <p className="text-xs sm:text-sm font-semibold text-[#F7EED7]">
                {mode === "login"
                  ? "Sign in to access your AI-powered Clash of Clans command center."
                  : "Register your WARROOM AI commander profile to save bases, strategies, and village data."}
              </p>
            </div>

            {errorMsg && (
              <div
                role="alert"
                id="warroom-form-error"
                className="rounded-xl bg-[#D84B42]/25 border-2 border-[#D84B42] px-3.5 py-2.5 flex items-start gap-2.5 text-xs sm:text-sm font-bold text-[#FFE3E1]"
              >
                <AlertCircle className="w-4 h-4 text-[#FF9D96] shrink-0 mt-0.5" />
                <span>{errorMsg}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4" noValidate aria-busy={submitting}>
              {/* Email / Identifier */}
              <div className="space-y-1.5">
                <label htmlFor="warroom-email" className="block text-xs font-extrabold uppercase tracking-wider text-[#FFD97D]">
                  Email Address
                </label>
                <div className="relative">
                  <Mail className="w-4 h-4 text-[#E6CFAF] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" aria-hidden="true" />
                  <input
                    id="warroom-email"
                    aria-invalid={Boolean(errorMsg)}
                    aria-describedby={errorMsg ? "warroom-form-error" : undefined}
                    type="email"
                    autoComplete="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="chief@warroom.ai"
                    disabled={submitting}
                    className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-[#2F1A0E]/90 border-2 border-[#A66B3D] text-sm font-bold text-[#FFF9E8] placeholder-[#B89B78] focus:outline-none focus:border-[#F5BD45] transition-colors"
                  />
                </div>
              </div>

              {mode === "register" && (
                <>
                  <div className="space-y-1.5">
                    <label htmlFor="warroom-username" className="block text-xs font-extrabold uppercase tracking-wider text-[#FFD97D]">
                      Commander Username
                    </label>
                    <div className="relative">
                      <User className="w-4 h-4 text-[#E6CFAF] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" aria-hidden="true" />
                      <input
                        id="warroom-username"
                    aria-invalid={Boolean(errorMsg)}
                    aria-describedby={errorMsg ? "warroom-form-error" : undefined}
                        type="text"
                        autoComplete="username"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        placeholder="warroom_chief"
                        disabled={submitting}
                        className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-[#2F1A0E]/90 border-2 border-[#A66B3D] text-sm font-bold text-[#FFF9E8] placeholder-[#B89B78] focus:outline-none focus:border-[#F5BD45] transition-colors"
                      />
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="warroom-fullname" className="block text-xs font-extrabold uppercase tracking-wider text-[#FFD97D]">
                      Commander Name (Optional)
                    </label>
                    <input
                      id="warroom-fullname"
                    aria-invalid={Boolean(errorMsg)}
                    aria-describedby={errorMsg ? "warroom-form-error" : undefined}
                      type="text"
                      autoComplete="name"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Chief Aryan"
                      disabled={submitting}
                      className="w-full px-3.5 py-2.5 rounded-xl bg-[#2F1A0E]/90 border-2 border-[#A66B3D] text-sm font-bold text-[#FFF9E8] placeholder-[#B89B78] focus:outline-none focus:border-[#F5BD45] transition-colors"
                    />
                  </div>
                </>
              )}

              {/* Password */}
              <div className="space-y-1.5">
                <label htmlFor="warroom-password" className="block text-xs font-extrabold uppercase tracking-wider text-[#FFD97D]">
                  Password
                </label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-[#E6CFAF] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" aria-hidden="true" />
                  <input
                    id="warroom-password"
                    aria-invalid={Boolean(errorMsg)}
                    aria-describedby={errorMsg ? "warroom-form-error" : undefined}
                    type={showPassword ? "text" : "password"}
                    autoComplete={mode === "login" ? "current-password" : "new-password"}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    disabled={submitting}
                    className="w-full pl-10 pr-11 py-2.5 rounded-xl bg-[#2F1A0E]/90 border-2 border-[#A66B3D] text-sm font-bold text-[#FFF9E8] placeholder-[#B89B78] focus:outline-none focus:border-[#F5BD45] transition-colors"
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    onClick={() => setShowPassword((v) => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-[#E6CFAF] hover:text-[#FFD97D] p-1"
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                {mode === "register" && (
                  <p className="text-[11px] font-semibold text-[#E6CFAF]">
                    Use at least 8 characters with both letters and numbers.
                  </p>
                )}
              </div>

              {/* Remember me */}
              <div className="flex items-center justify-between gap-2 text-xs font-bold text-[#F7EED7]">
                <label className="inline-flex items-center gap-2 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                    disabled={submitting}
                    className="w-4 h-4 rounded accent-[#F5BD45]"
                  />
                  <span>Remember me on this device</span>
                </label>
              </div>

              {/* Submit CTA */}
              <GameButton
                type="submit"
                variant="gold"
                size="lg"
                disabled={submitting}
                className="w-full justify-center"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    {mode === "login" ? "AUTHENTICATING..." : "CREATING ACCOUNT..."}
                  </>
                ) : mode === "login" ? (
                  "ENTER WAR ROOM"
                ) : (
                  "CREATE ACCOUNT & ENTER"
                )}
              </GameButton>
            </form>

            {/* Toggle Login / Register */}
            <div className="pt-3 border-t border-[#A66B3D]/50 text-center text-xs font-bold text-[#E6CFAF]">
              {mode === "login" ? (
                <span>
                  New commander?{" "}
                  <button
                    type="button"
                    onClick={() => {
                      setMode("register");
                      setErrorMsg("");
                    }}
                    className="text-[#FFD97D] hover:underline font-extrabold"
                  >
                    Register a new account
                  </button>
                </span>
              ) : (
                <span>
                  Already have an account?{" "}
                  <button
                    type="button"
                    onClick={() => {
                      setMode("login");
                      setErrorMsg("");
                    }}
                    className="text-[#FFD97D] hover:underline font-extrabold"
                  >
                    Sign in instead
                  </button>
                </span>
              )}
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
