

import { FinalAnswerTool } from "./task_tools/final_answer_tool.js";
import { UserUpdateTool } from "./task_tools/user_update_tool.js";


export class FrontToolLoader {
  
  constructor() {

    this.finalAnswerTool = new FinalAnswerTool();
    this.userUpdateTool = new UserUpdateTool();



  }

  
  getAllTools() {
    return [
      this.finalAnswerTool,
      this.userUpdateTool,



    ];
  }

  
  getAllToolSpecs() {
    return this.getAllTools().map((tool) => tool.getToolSpec());
  }

  
  getToolMapping() {
    const mapping = {};
    this.getAllTools().forEach((tool) => {
      mapping[tool.getToolName()] = tool.invoke.bind(tool);
    });
    return mapping;
  }

  
  contains(toolName) {
    return this.getAllToolSpecs().some((spec) => spec.name === toolName);
  }
}
