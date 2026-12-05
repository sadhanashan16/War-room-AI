import React from "react";

export function ResourceIcon({ type = "gold", className = "w-5 h-5" }) {
  if (type === "gold") {
    return (
      <svg viewBox="0 0 32 32" className={className} fill="none">
        <circle cx="16" cy="16" r="14" fill="#B77B25" />
        <circle cx="16" cy="15" r="12" fill="#F5BD45" stroke="#FFE99B" strokeWidth="2" />
        <circle cx="16" cy="15" r="7.5" fill="#E39D20" stroke="#FFF2B8" strokeWidth="1.2" />
        <path d="M16 10.5V19.5M13.5 13.5L16 10.5L18.5 13.5" stroke="#FFF8D6" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    );
  }
  if (type === "elixir") {
    return (
      <svg viewBox="0 0 32 32" className={className} fill="none">
        <path
          d="M16 3C16 3 6 13.5 6 20.5C6 26.02 10.48 30 16 30C21.52 30 26 26.02 26 20.5C26 13.5 16 3 16 3Z"
          fill="#B65BDF"
          stroke="#ECC3FF"
          strokeWidth="2"
        />
        <ellipse cx="12.5" cy="19" rx="2.3" ry="4.2" transform="rotate(-18 12.5 19)" fill="#F3D6FF" opacity="0.7" />
      </svg>
    );
  }
  if (type === "darkElixir") {
    return (
      <svg viewBox="0 0 32 32" className={className} fill="none">
        <path
          d="M16 3C16 3 6 13.5 6 20.5C6 26.02 10.48 30 16 30C21.52 30 26 26.02 26 20.5C26 13.5 16 3 16 3Z"
          fill="#57234F"
          stroke="#B575AC"
          strokeWidth="2"
        />
        <path d="M16 9C16 9 11 15.5 11 20C11 22.8 13.2 25 16 25C18.8 25 21 22.8 21 20C21 15.5 16 9 16 9Z" fill="#2A0F27" />
        <ellipse cx="12.5" cy="19.5" rx="1.8" ry="3.2" transform="rotate(-18 12.5 19.5)" fill="#D293C8" opacity="0.55" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 32 32" className={className} fill="none">
      <polygon points="16,3 27,10 24,25 16,29 8,25 5,10" fill="#75A947" stroke="#D1F5A8" strokeWidth="2" />
      <polygon points="16,7 22,12 19,23 13,23 10,12" fill="#A5E067" opacity="0.75" />
    </svg>
  );
}

export function TownHallIllustration({ level = 15, className = "w-28 h-28" }) {
  return (
    <svg viewBox="0 0 140 140" className={className} fill="none">
      {/* Grass base */}
      <ellipse cx="70" cy="116" rx="56" ry="16" fill="#2B522D" />
      <ellipse cx="70" cy="113" rx="50" ry="13" fill="#75A947" stroke="#456E2B" strokeWidth="2" />
      {/* Stone plinth */}
      <polygon points="28,108 70,124 112,108 112,92 70,108 28,92" fill="#63686B" stroke="#3B3F42" strokeWidth="2" />
      <polygon points="28,92 70,76 112,92 70,108" fill="#85898B" stroke="#A6AAAC" strokeWidth="1.5" />
      {/* Main fortress walls */}
      <rect x="38" y="54" width="64" height="44" rx="6" fill="#462849" stroke="#2D1730" strokeWidth="2.5" />
      <rect x="44" y="60" width="52" height="34" rx="4" fill="#57234F" />
      {/* Gold trims & pillars */}
      <rect x="36" y="52" width="10" height="46" rx="3" fill="#B77B25" stroke="#F5BD45" strokeWidth="1.5" />
      <rect x="94" y="52" width="10" height="46" rx="3" fill="#B77B25" stroke="#F5BD45" strokeWidth="1.5" />
      {/* Gate */}
      <path d="M58 98V77C58 70.4 63.4 65 70 65C76.6 65 82 70.4 82 77V98H58Z" fill="#2A160B" stroke="#F5BD45" strokeWidth="2.5" />
      {/* Arcane TH15 roof */}
      <polygon points="24,58 70,22 116,58 70,74" fill="#5B2D86" stroke="#F5BD45" strokeWidth="3" />
      <polygon points="34,55 70,27 106,55 70,68" fill="#7A3EB3" />
      {/* Giga Inferno crystal */}
      <polygon points="70,14 82,30 70,46 58,30" fill="#55B9E8" stroke="#E0F7FF" strokeWidth="2.5" />
      <polygon points="70,18 76,30 70,42 64,30" fill="#B6ECFF" />
      {/* Banner badge */}
      <rect x="52" y="103" width="36" height="18" rx="6" fill="#F5BD45" stroke="#6E4609" strokeWidth="2" />
      <text x="70" y="116" textAnchor="middle" fill="#3B2007" fontSize="11" fontWeight="900" fontFamily="Nunito, sans-serif">
        TH {level}
      </text>
    </svg>
  );
}

export function WarShieldCrest({ className = "w-10 h-10" }) {
  return (
    <svg viewBox="0 0 48 48" className={className} fill="none">
      <path
        d="M24 4L41 11V24C41 34.2 33.4 41.8 24 45C14.6 41.8 7 34.2 7 24V11L24 4Z"
        fill="#70452B"
        stroke="#F5BD45"
        strokeWidth="3"
      />
      <path
        d="M24 8.5L36.5 13.8V23.8C36.5 31.6 30.8 37.6 24 40.3C17.2 37.6 11.5 31.6 11.5 23.8V13.8L24 8.5Z"
        fill="#D84B42"
      />
      <path d="M17 17L31 31M31 17L17 31" stroke="#F5BD45" strokeWidth="3.4" strokeLinecap="round" />
      <circle cx="24" cy="24" r="4.5" fill="#FFF7E2" stroke="#B77B25" strokeWidth="2" />
    </svg>
  );
}

/**
 * Rich top-down War Base tactical map illustration aligned with mockBaseAnalysis & mockStrategies coordinates.
 */
export function EnemyWarBaseCanvas() {
  return (
    <svg viewBox="0 0 1000 660" className="w-full h-full block select-none" preserveAspectRatio="xMidYMid slice">
      <defs>
        <radialGradient id="meadowGrad" cx="50%" cy="50%" r="70%">
          <stop offset="0%" stopColor="#84BD52" />
          <stop offset="65%" stopColor="#699D3D" />
          <stop offset="100%" stopColor="#467229" />
        </radialGradient>
        <pattern id="grassCheck" width="40" height="40" patternUnits="userSpaceOnUse">
          <rect width="20" height="20" fill="#ffffff" fillOpacity="0.035" />
          <rect x="20" y="20" width="20" height="20" fill="#ffffff" fillOpacity="0.035" />
        </pattern>
      </defs>

      {/* Grass village terrain */}
      <rect width="1000" height="660" fill="url(#meadowGrad)" />
      <rect width="1000" height="660" fill="url(#grassCheck)" />

      {/* Forest border trees */}
      {[
        [45, 45], [120, 35], [880, 40], [955, 70], [45, 610], [115, 625], [890, 620], [960, 585],
        [40, 310], [960, 330],
      ].map(([cx, cy], idx) => (
        <g key={idx}>
          <ellipse cx={cx} cy={cy + 14} rx="22" ry="10" fill="#254218" opacity="0.45" />
          <circle cx={cx} cy={cy} r="22" fill="#315B35" stroke="#1E3A21" strokeWidth="3" />
          <circle cx={cx - 5} cy={cy - 6} r="12" fill="#4B8346" />
        </g>
      ))}

      {/* Outer village tile border */}
      <rect x="130" y="75" width="740" height="510" rx="22" fill="#5D8F35" stroke="#426925" strokeWidth="4" strokeDasharray="12 8" />

      {/* Outer Wall Ring */}
      <rect x="210" y="130" width="580" height="400" rx="18" fill="#527F30" stroke="#7A7F82" strokeWidth="14" />
      <rect x="210" y="130" width="580" height="400" rx="18" fill="none" stroke="#B6BABC" strokeWidth="3" strokeDasharray="14 6" />

      {/* Inner compartment walls */}
      <path d="M210 330 H790 M465 130 V530 M585 130 V530" stroke="#787D80" strokeWidth="11" />
      <path d="M210 330 H790 M465 130 V530 M585 130 V530" stroke="#BFC4C7" strokeWidth="2.5" strokeDasharray="10 6" />

      {/* Core TH15 Dead-Zone Box */}
      <rect x="455" y="235" width="175" height="175" rx="14" fill="#3B5C25" stroke="#F5BD45" strokeWidth="3" strokeOpacity="0.45" />

      {/* Town Hall 15 (52%, 46% -> ~520, 303) */}
      <g transform="translate(520,303)">
        <rect x="-38" y="-34" width="76" height="68" rx="10" fill="#492350" stroke="#F5BD45" strokeWidth="4" />
        <polygon points="-28,-22 0,-38 28,-22 28,22 0,34 -28,22" fill="#6F3787" stroke="#D9A7FF" strokeWidth="2" />
        <circle cx="0" cy="0" r="14" fill="#55B9E8" stroke="#FFFFFF" strokeWidth="2.5" />
        <text x="0" y="4" textAnchor="middle" fill="#1C1427" fontSize="11" fontWeight="900">TH15</text>
      </g>

      {/* Monolith (58%, 54% -> ~580, 356) */}
      <g transform="translate(580,356)">
        <rect x="-20" y="-20" width="40" height="40" rx="8" fill="#2A1635" stroke="#B65BDF" strokeWidth="3" />
        <polygon points="0,-13 11,0 0,13 -11,0" fill="#D47BFF" />
      </g>

      {/* Eagle Artillery (38%, 34% -> ~380, 224) */}
      <g transform="translate(380,224)">
        <rect x="-26" y="-24" width="52" height="48" rx="9" fill="#63676B" stroke="#F5BD45" strokeWidth="3" />
        <circle cx="0" cy="0" r="15" fill="#D9A336" stroke="#FFF4C2" strokeWidth="2" />
        <text x="0" y="4" textAnchor="middle" fill="#3B2007" fontSize="10" fontWeight="900">EA</text>
      </g>

      {/* Single Inferno West (43%, 55% -> ~430, 363) */}
      <g transform="translate(430,363)">
        <circle cx="0" cy="0" r="20" fill="#3B2018" stroke="#D84B42" strokeWidth="3.5" />
        <circle cx="0" cy="0" r="9" fill="#FF7954" />
      </g>

      {/* Multi Inferno East (64%, 38% -> ~640, 250) */}
      <g transform="translate(640,250)">
        <circle cx="0" cy="0" r="20" fill="#3B2018" stroke="#D84B42" strokeWidth="3.5" />
        <circle cx="-6" cy="-4" r="4" fill="#FF9C54" />
        <circle cx="6" cy="-4" r="4" fill="#FF9C54" />
        <circle cx="0" cy="6" r="4" fill="#FF9C54" />
      </g>

      {/* Multi Inferno South (35%, 67% -> ~350, 442) */}
      <g transform="translate(350,442)">
        <circle cx="0" cy="0" r="18" fill="#3B2018" stroke="#D84B42" strokeWidth="3" />
        <circle cx="0" cy="0" r="7" fill="#FF8C54" />
      </g>

      {/* Scattershot West (32%, 48% -> ~320, 317) */}
      <g transform="translate(320,317)">
        <rect x="-21" y="-21" width="42" height="42" rx="10" fill="#70452B" stroke="#F5BD45" strokeWidth="3" />
        <circle cx="0" cy="0" r="11" fill="#D84B42" />
      </g>

      {/* Scattershot East (70%, 52% -> ~700, 343) */}
      <g transform="translate(700,343)">
        <rect x="-21" y="-21" width="42" height="42" rx="10" fill="#70452B" stroke="#F5BD45" strokeWidth="3" />
        <circle cx="0" cy="0" r="11" fill="#D84B42" />
      </g>

      {/* Clan Castle (47%, 59% -> ~470, 389) */}
      <g transform="translate(470,389)">
        <rect x="-22" y="-20" width="44" height="40" rx="8" fill="#7B8083" stroke="#E2E5E7" strokeWidth="2.5" />
        <rect x="-12" y="-10" width="24" height="20" rx="4" fill="#B77B25" />
        <text x="0" y="4" textAnchor="middle" fill="#FFF9E8" fontSize="10" fontWeight="900">CC</text>
      </g>

      {/* Air Defenses */}
      {[
        [280, 211],
        [710, 211],
        [290, 430],
        [720, 435],
      ].map(([x, y], i) => (
        <g key={i} transform={`translate(${x},${y})`}>
          <rect x="-15" y="-15" width="30" height="30" rx="6" fill="#5A331C" stroke="#F5BD45" strokeWidth="2" />
          <polygon points="0,-10 9,7 -9,7" fill="#D84B42" stroke="#FFD670" strokeWidth="1.5" />
        </g>
      ))}

      {/* X-Bows */}
      {[
        [480, 218],
        [600, 218],
        [440, 445],
        [605, 445],
      ].map(([x, y], i) => (
        <g key={i} transform={`translate(${x},${y})`}>
          <rect x="-14" y="-14" width="28" height="28" rx="6" fill="#3D4144" stroke="#B65BDF" strokeWidth="2" />
          <path d="M-8 0 H8 M0 -8 V8" stroke="#E5B8FF" strokeWidth="2.5" />
        </g>
      ))}

      {/* Outer perimeter trash buildings / storages / collectors */}
      {[
        [175, 435, "#F5BD45"], [185, 360, "#B65BDF"], [250, 145, "#F5BD45"],
        [755, 435, "#F5BD45"], [640, 515, "#B65BDF"], [360, 145, "#85898B"],
        [815, 290, "#70452B"], [810, 390, "#B65BDF"], [180, 230, "#70452B"],
      ].map(([x, y, fill], i) => (
        <rect key={i} x={x - 14} y={y - 14} width="28" height="28" rx="6" fill={fill} fillOpacity="0.88" stroke="#2B1A0D" strokeWidth="2" />
      ))}
    </svg>
  );
}
