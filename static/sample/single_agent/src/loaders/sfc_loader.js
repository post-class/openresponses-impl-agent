
import * as Vue from "vue";
import { loadModule } from "vue3-sfc-loader";
import { moduleCache } from "./module_cache.js";
import { addStyle } from "./style_injector.js";


function getProtocol() {
  if (globalThis.location && globalThis.location.protocol) {
    return globalThis.location.protocol;
  }
  return "http:";
}


function getOrigin() {
  if (globalThis.location && globalThis.location.origin) {
    return globalThis.location.origin;
  }
  return "";
}


function resolveUrl(url) {
  var normalized = String(url == null ? "" : url).trim();
  if (normalized.indexOf("http://") === 0 || normalized.indexOf("https://") === 0) {
    return normalized;
  }
  if (normalized.indexOf("//") === 0) {
    return getProtocol() + normalized;
  }
  if (/^[\w.-]+:\d+\//.test(normalized)) {
    return getProtocol() + "//" + normalized;
  }
  if (/^\/[\w.-]+:\d+\//.test(normalized)) {
    return getProtocol() + "//" + normalized.slice(1);
  }
  if (globalThis.location && normalized.indexOf(globalThis.location.host) === 0) {
    return globalThis.location.protocol + "//" + normalized;
  }
  if (normalized.indexOf("/") === 0) {
    return getOrigin() + normalized;
  }
  return new URL(normalized, import.meta.url).href;
}


function pathResolve(payload) {
  var refPath = payload && payload.refPath ? payload.refPath.toString() : "";
  var relPath = payload && payload.relPath ? payload.relPath.toString() : "";
  if (!refPath) {
    return relPath;
  }
  if (relPath.indexOf("http://") === 0 || relPath.indexOf("https://") === 0) {
    return relPath;
  }
  if (relPath.indexOf("//") === 0) {
    return getProtocol() + relPath;
  }
  if (relPath.indexOf(".") !== 0 && relPath.indexOf("/") !== 0) {
    return relPath;
  }
  var base = refPath;
  if (base.indexOf("http://") !== 0 && base.indexOf("https://") !== 0) {
    if (base.indexOf("/") === 0) {
      base = getOrigin() + base;
    } else {
      base = getOrigin() + "/" + base;
    }
  }
  try {
    return new URL(relPath, base).href;
  } catch (error) {
    return relPath;
  }
}


var options = {
  moduleCache: Object.assign({ vue: Vue }, moduleCache),
  pathResolve: pathResolve,
  log: function log(type, message) {
    if (globalThis.__sfcLogs) {
      globalThis.__sfcLogs.push({ type: type, message: message });
    }
    if (type === "error") {
      console.error(message);
    } else if (type === "warn") {
      console.warn(message);
    } else {
      console.log(message);
    }
  },
  getFile: function getFile(url) {
    var resolved = resolveUrl(url);
    return fetch(resolved).then(function (response) {
      if (!response.ok) {
        throw new Error("Failed to load SFC: " + resolved);
      }
      return response.text();
    });
  },
  addStyle: addStyle,
};


function loadSfcModule(url) {
  return loadModule(resolveUrl(url), options);
}

export { loadSfcModule };
