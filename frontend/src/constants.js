// Mirrors a subset of backend config.STATIC_CONFIG needed for direct links in the UI.
// The source of truth for chat replies is always the backend; this is only for href targets.
function getStaticConfigUrls() {
  const runtimeEnv =
    typeof import.meta !== "undefined" && import.meta.env ? import.meta.env : {};
  const runtimeOverrides =
    typeof window !== "undefined" && window.__IFHE_STATIC_CONFIG__
      ? window.__IFHE_STATIC_CONFIG__
      : {};

  const env = { ...runtimeEnv, ...runtimeOverrides };

  return {
    applyNow: env.VITE_APPLY_NOW_URL || env.applyNowUrl || "https://ifheindia.org/online-registration",
    programs: env.VITE_PROGRAMS_URL || env.programsUrl || "https://www.ifheindia.org/programs",
    website: env.VITE_WEBSITE_URL || env.websiteUrl || "https://www.ifheindia.org",
    googleMaps:
      env.VITE_GOOGLE_MAPS_URL ||
      env.googleMapsUrl ||
      "https://maps.google.com/?q=IFHE+Donthanapally+Shankarapalli+Road+Hyderabad",
  };
}

export const STATIC_CONFIG_URLS = getStaticConfigUrls();
