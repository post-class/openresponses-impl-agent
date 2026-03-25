
export class UuidUtil {
  
  static generateDirectorySafeUuid() {
    if (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function") {
      return globalThis.crypto.randomUUID().replace(/-/g, "");
    }

    const randomHex = () => Math.random().toString(16).slice(2);
    return `${randomHex()}${randomHex()}${randomHex()}${randomHex()}`.slice(0, 32);
  }

  
  static formatTimestamp(date) {
    const pad = (num) => String(num).padStart(2, "0");
    const year = date.getFullYear();
    const month = pad(date.getMonth() + 1);
    const day = pad(date.getDate());
    const hours = pad(date.getHours());
    const minutes = pad(date.getMinutes());
    const seconds = pad(date.getSeconds());
    return `${year}${month}${day}${hours}${minutes}${seconds}`;
  }

  
  static generateTimestampedId() {
    const timestamp = UuidUtil.formatTimestamp(new Date());
    const uuid = UuidUtil.generateDirectorySafeUuid();
    return `${timestamp}_${uuid}`;
  }
}

