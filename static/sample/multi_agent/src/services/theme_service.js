
export class ThemeService {
  
  static getDefaultThemeId() {
    return "carbon";
  }

  
  static normalizeThemeId(candidate) {
    const trimmed = typeof candidate === "string" ? candidate.trim() : "";
    if (trimmed === "original" || trimmed === "material" || trimmed === "carbon") {
      return trimmed;
    }
    return ThemeService.getDefaultThemeId();
  }

  
  static applyTheme(themeId) {
    const normalized = ThemeService.normalizeThemeId(themeId);
    if (typeof document === "undefined") {
      return normalized;
    }
    const root = document.documentElement;
    if (!root) {
      return normalized;
    }
    if (normalized === ThemeService.getDefaultThemeId()) {
      root.removeAttribute("data-theme");
    } else {
      root.setAttribute("data-theme", normalized);
    }
    const link = document.getElementById("theme-stylesheet");
    if (link && link.tagName && link.tagName.toLowerCase() === "link") {
      try {
        const resolved = new URL(
          `../../assets/css/theme/${normalized}/app.css`,
          import.meta.url
        ).href;
        link.setAttribute("href", resolved);
      } catch (error) {
        console.warn("Theme stylesheet update failed:", error);
      }
    }
    return normalized;
  }
}
