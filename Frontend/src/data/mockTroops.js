export const TROOPS = [
  { id: "balloon", name: "Balloon", level: 10, maxLevel: 10, housingSpace: 5, type: "Air", short: "LOON", color: "#D84B42" },
  { id: "dragon", name: "Dragon", level: 10, maxLevel: 10, housingSpace: 20, type: "Air", short: "DRAG", color: "#E67E22" },
  { id: "dragon_rider", name: "Dragon Rider", level: 3, maxLevel: 3, housingSpace: 25, type: "Air", short: "DRID", color: "#55B9E8" },
  { id: "electro_dragon", name: "Electro Dragon", level: 5, maxLevel: 6, housingSpace: 30, type: "Air", short: "EDRG", color: "#3B82F6" },
  { id: "healer", name: "Healer", level: 8, maxLevel: 8, housingSpace: 14, type: "Air Support", short: "HEAL", color: "#F5BD45" },
  { id: "super_wall_breaker", name: "Super Wall Breaker", level: 11, maxLevel: 11, housingSpace: 8, type: "Ground", short: "SWB", color: "#F97316" },
  { id: "baby_dragon", name: "Baby Dragon", level: 9, maxLevel: 9, housingSpace: 10, type: "Air", short: "BDRG", color: "#75A947" },
  { id: "hog_rider", name: "Hog Rider", level: 11, maxLevel: 12, housingSpace: 5, type: "Ground", short: "HOG", color: "#70452B" },
  { id: "miner", name: "Miner", level: 8, maxLevel: 9, housingSpace: 6, type: "Ground", short: "MINR", color: "#85898B" },
  { id: "bowler", name: "Bowler", level: 6, maxLevel: 7, housingSpace: 6, type: "Ground", short: "BOWL", color: "#B65BDF" },
  { id: "ice_golem", name: "Ice Golem", level: 7, maxLevel: 7, housingSpace: 15, type: "Ground", short: "IGOL", color: "#55B9E8" },
  { id: "yeti", name: "Yeti", level: 5, maxLevel: 5, housingSpace: 18, type: "Ground", short: "YETI", color: "#60A5FA" },
  { id: "wizard", name: "Wizard", level: 11, maxLevel: 11, housingSpace: 4, type: "Ground", short: "WIZ", color: "#6366F1" },
  { id: "minion", name: "Minion", level: 11, maxLevel: 11, housingSpace: 2, type: "Air", short: "MIN", color: "#57234F" },
  { id: "sneaky_goblin", name: "Sneaky Goblin", level: 8, maxLevel: 9, housingSpace: 3, type: "Ground", short: "SGOB", color: "#65A30D" },
];

export const SPELLS = [
  { id: "rage", name: "Rage Spell", level: 6, maxLevel: 6, housingSpace: 2, color: "#B65BDF", short: "RAGE" },
  { id: "freeze", name: "Freeze Spell", level: 6, maxLevel: 7, housingSpace: 1, color: "#55B9E8", short: "FRZ" },
  { id: "clone", name: "Clone Spell", level: 8, maxLevel: 8, housingSpace: 3, color: "#38BDF8", short: "CLON" },
  { id: "invisibility", name: "Invisibility Spell", level: 4, maxLevel: 4, housingSpace: 1, color: "#94A3B8", short: "INVS" },
  { id: "healing", name: "Healing Spell", level: 8, maxLevel: 9, housingSpace: 2, color: "#F5BD45", short: "HEAL" },
  { id: "poison", name: "Poison Spell", level: 9, maxLevel: 9, housingSpace: 1, color: "#7C3AED", short: "POIS" },
  { id: "jump", name: "Jump Spell", level: 5, maxLevel: 5, housingSpace: 2, color: "#75A947", short: "JUMP" },
];

export const HEROES = [
  { id: "bk", name: "Barbarian King", level: 88, maxLevel: 90, role: "Tank & Funnel", equipment: "Giant Gauntlet + Rage Vial", color: "#F5BD45" },
  { id: "aq", name: "Archer Queen", level: 89, maxLevel: 90, role: "Charge & Core Snipe", equipment: "Frozen Arrow + Invisibility Vial", color: "#B65BDF" },
  { id: "gw", name: "Grand Warden", level: 64, maxLevel: 65, role: "Eternal Tome Aura", equipment: "Eternal Tome + Healing Tome", color: "#55B9E8" },
  { id: "rc", name: "Royal Champion", level: 38, maxLevel: 40, role: "Defense Finisher", equipment: "Seeking Shield + Haste Vial", color: "#D84B42" },
];

export const SIEGE_MACHINES = [
  { id: "blimp", name: "Battle Blimp", level: 4, maxLevel: 4, role: "Core TH / Scattershot Bomb", ccTroops: "2x Dragon, 2x Balloon" },
  { id: "log_launcher", name: "Log Launcher", level: 4, maxLevel: 4, role: "Wall Opening & Eagle Chip", ccTroops: "1x Yeti, 2x Valkyrie, 1x Wizard" },
  { id: "siege_barracks", name: "Siege Barracks", level: 4, maxLevel: 4, role: "Wide Funnel & Hog Reinforcement", ccTroops: "8x Hog Rider, 2x Wizard" },
  { id: "flame_flinger", name: "Flame Flinger", level: 4, maxLevel: 4, role: "Corner Compartment Clear", ccTroops: "2x Yeti, 1x Hog Rider" },
];

export const ARMY_CAPACITY = {
  troopsMax: 300,
  spellsMax: 11,
};
