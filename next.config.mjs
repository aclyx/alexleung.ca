import phases from "next/constants.js";

import { writeViewer } from "./scripts/moonwatch/pack.mjs";

/** @returns {Promise<import('next').NextConfig>} */
export default async function nextConfig(phase) {
  // Prepare public/ before Next discovers static files, including direct
  // next dev and next build invocations. Jest also reads this config.
  const prepare =
    phase === phases.PHASE_DEVELOPMENT_SERVER ||
    phase === phases.PHASE_PRODUCTION_BUILD;
  return {
    output: "export",
    trailingSlash: true,
    images: {
      unoptimized: true,
    },
    env: prepare ? await writeViewer() : {},
  };
}
