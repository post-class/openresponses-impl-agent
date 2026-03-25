


export class FrontToolBase {
  
  getToolName() {
    throw new Error("getToolName() must be implemented by subclass");
  }

  
  getToolSpec() {
    throw new Error("getToolSpec() must be implemented by subclass");
  }

  
  async invoke(...args) {
    throw new Error("invoke() must be implemented by subclass");
  }
}
