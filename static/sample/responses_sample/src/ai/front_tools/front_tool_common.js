


export const FRONT_TOOL_NAME_PREFIX = "front_";


export const STATUS_OK = "ok";
export const STATUS_ERROR = "error";


export class ToolException extends Error {
  
  constructor(message) {
    super(message);
    this.name = "ToolException";
  }
}


export const ALLOWED_DIR_WRITE = ["/tmp"];


export function isWriteAllowed(path) {


  console.warn("isWriteAllowed: File system access is not available in browser environment");
  return false;
}
