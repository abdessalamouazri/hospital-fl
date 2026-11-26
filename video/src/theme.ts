import { loadFont as loadSans } from "@remotion/google-fonts/IBMPlexSans";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";

const sans = loadSans("normal", { weights: ["400", "500", "600"], subsets: ["latin"] });
const mono = loadMono("normal", { weights: ["400", "500"], subsets: ["latin"] });

export const FONT = { sans: sans.fontFamily, mono: mono.fontFamily };

export const C = {
  bg: "#0f1420",
  surface: "#182030",
  surface2: "#1f2a3d",
  line: "#2b3648",
  text: "#e8ecf3",
  muted: "#9aa6b8",
  faint: "#5f6b7d",
  accent: "#7cc4ff",
  warn: "#ff7a6b",
  ok: "#4ad295",
  cleveland: "#3987e5",
  hungarian: "#d95926",
  switzerland: "#c98500",
  va: "#199e70",
};

export type HospitalKey = "cleveland" | "hungarian" | "switzerland" | "va";

export const HOSPITALS: { key: HospitalKey; name: string; short: string; color: string }[] = [
  { key: "cleveland", name: "Cleveland", short: "CLE", color: C.cleveland },
  { key: "hungarian", name: "Hungary", short: "HUN", color: C.hungarian },
  { key: "switzerland", name: "Switzerland", short: "SWI", color: C.switzerland },
  { key: "va", name: "Long Beach VA", short: "VA", color: C.va },
];

/** Version 3: the five-site federation (Tehran joined in Phase 8). */
export const TEHRAN = "#b06fd8";
export type HospitalKey5 = HospitalKey | "tehran";
export const HOSPITALS5: { key: HospitalKey5; name: string; short: string; color: string }[] = [
  ...HOSPITALS,
  { key: "tehran", name: "Tehran", short: "TEH", color: TEHRAN },
];
