import { AppConstants } from "../constants/app_constants.js";


export class LocalStorageService {
  
  static load() {
    try {
      const raw = localStorage.getItem(AppConstants.storageKey);
      if (!raw) {
        return null;
      }
      return JSON.parse(raw);
    } catch (error) {
      console.warn("localStorage load failed:", error);
      return null;
    }
  }

  
  static save(payload) {
    try {
      localStorage.setItem(AppConstants.storageKey, JSON.stringify(payload));
    } catch (error) {
      console.warn("localStorage save failed:", error);
    }
  }

  
  static clear() {
    try {
      localStorage.removeItem(AppConstants.storageKey);
    } catch (error) {
      console.warn("localStorage clear failed:", error);
    }
  }
}
