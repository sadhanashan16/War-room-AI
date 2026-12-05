export const DEFAULT_ENEMY_BASE = {
  id: "base-crimson-citadel",
  name: "Crimson Citadel — War Target #3",
  townHall: 15,
  archetype: "Anti-3 Star Offset Core Box",
  warWeight: "144,000",
  estimatedCc: "1x Lava Hound, 2x Headhunter, 5x Archer",
  summary:
    "Symmetric western Scattershot pockets leave the 9 o'clock entry vulnerable to a compact Queen Charge, while an offset Town Hall & Monolith core creates high Battle Blimp Clone value.",
};

export const DETECTED_STRUCTURES = [
  { id: "st-th", type: "Town Hall", label: "Town Hall Lv.15", x: 52, y: 46, count: 1, threat: "Critical", confidence: 99, note: "Giga Inferno + Poison explosion on destruction." },
  { id: "st-mono", type: "Monolith", label: "Monolith Lv.2", x: 58, y: 54, count: 1, threat: "Critical", confidence: 97, note: "High single-target bonus damage vs Heroes and Dragons." },
  { id: "st-ea", type: "Eagle Artillery", label: "Eagle Artillery Lv.6", x: 38, y: 34, count: 1, threat: "High", confidence: 98, note: "Activates at 200 housing space; reachable from NW." },
  { id: "st-inf-1", type: "Inferno Tower", label: "Single-Target Inferno", x: 43, y: 55, count: 1, threat: "High", confidence: 96, note: "Locks onto Queen or King quickly; requires Freeze." },
  { id: "st-inf-2", type: "Inferno Tower", label: "Multi-Target Inferno", x: 64, y: 38, count: 1, threat: "High", confidence: 95, note: "Punishes Balloon swarms on eastern flank." },
  { id: "st-inf-3", type: "Inferno Tower", label: "Multi-Target Inferno", x: 35, y: 67, count: 1, threat: "High", confidence: 94, note: "Guards southern compartment." },
  { id: "st-scat-1", type: "Scattershot", label: "Scattershot West", x: 32, y: 48, count: 1, threat: "Critical", confidence: 96, note: "Splash zone threatens Healers if Queen steps inside." },
  { id: "st-scat-2", type: "Scattershot", label: "Scattershot East", x: 70, y: 52, count: 1, threat: "Critical", confidence: 95, note: "Covers NE Dragon pathing; priority Blimp target." },
  { id: "st-ad-1", type: "Air Defense", label: "Air Defense (4x)", x: 28, y: 32, count: 4, threat: "Medium", confidence: 97, note: "Two Air Defenses clustered near NW & NE." },
  { id: "st-xbow", type: "X-Bow", label: "X-Bows (4x Air/Ground)", x: 48, y: 33, count: 4, threat: "Medium", confidence: 93, note: "Set to Air & Ground; steady DPS in core ring." },
  { id: "st-at", type: "Archer Tower", label: "Archer Towers (8x)", x: 22, y: 56, count: 8, threat: "Low", confidence: 92, note: "Outer perimeter ring; easy funnel pickoffs." },
  { id: "st-can", type: "Cannon", label: "Cannons (7x)", x: 76, y: 66, count: 7, threat: "Low", confidence: 91, note: "Ground-only perimeter anchors." },
  { id: "st-wiz", type: "Wizard Tower", label: "Wizard Towers (5x)", x: 65, y: 68, count: 5, threat: "Medium", confidence: 92, note: "Splash threat to Cloned Balloons if un-frozen." },
  { id: "st-cc", type: "Clan Castle", label: "Clan Castle Lv.11", x: 47, y: 59, count: 1, threat: "High", confidence: 98, note: "Lured immediately by Queen Charge from 8-9 o'clock." },
  { id: "st-walls", type: "Walls", label: "Level 15-16 Wall Segments", x: 50, y: 74, count: 325, threat: "Medium", confidence: 99, note: "Compartmentalized dead-zone around Town Hall." },
];

export const OVERLAY_MARKERS = {
  threatZones: [
    { id: "tz-1", label: "Core Giga + Monolith Killzone", x: 55, y: 50, r: 15, severity: "Critical", detail: "Combined Town Hall Giga Inferno, Monolith, and Spell Tower poison." },
    { id: "tz-2", label: "Western Single Inferno Pocket", x: 40, y: 53, r: 11, severity: "High", detail: "Single Inferno + Scattershot crossfire; keep Freeze ready." },
  ],
  defenseCoverage: [
    { id: "dc-1", label: "Air Defense NW Radius", x: 28, y: 32, r: 14, detail: "Covers NW funnel; target early with Queen or Baby Dragon." },
    { id: "dc-2", label: "Eagle Artillery Range", x: 38, y: 34, r: 22, detail: "Global bombardment once 200 housing space is deployed." },
    { id: "dc-3", label: "Eastern Scattershot Arc", x: 70, y: 52, r: 13, detail: "High splash zone vs Dragon / Balloon cluster." },
  ],
  entryPoints: [
    { id: "ep-1", label: "Optimal Entry: 9:30 West", x: 18, y: 46, score: "94/100", detail: "Direct Super Wall Breaker access into Scattershot + Eagle path." },
    { id: "ep-2", label: "Secondary Entry: 11:30 North", x: 45, y: 15, score: "76/100", detail: "Fast Eagle snipe, but exposes Queen to two X-Bows early." },
  ],
  funnelOpportunities: [
    { id: "fn-1", label: "South-West Trash Clear", x: 20, y: 66, detail: "1x Baby Dragon clears 4 outer collectors uncontested." },
    { id: "fn-2", label: "North-West King Funnel", x: 27, y: 22, detail: "Barbarian King + Siege clears 11 o'clock flank for Dragons." },
  ],
  clanCastleRange: [
    { id: "cc-1", label: "Clan Castle Trigger Ring", x: 47, y: 59, r: 17, detail: "Triggered as soon as Queen breaches western wall." },
  ],
  trapZones: [
    { id: "tr-1", label: "Likely Seeking Air Mines", x: 48, y: 42, detail: "2x2 gap between TH and Eagle frequently holds SAMs." },
    { id: "tr-2", label: "Giant Bomb / Tornado Suspect", x: 57, y: 44, detail: "Gap beside Town Hall often hides Tornado Trap against Blimp." },
  ],
};
