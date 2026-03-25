
export class AggregatedMessageModel {
  
  static create(payload) {
    return {
      id: typeof payload.id === "string" ? payload.id : "",
      role: typeof payload.role === "string" ? payload.role : "assistant",
      text: typeof payload.text === "string" ? payload.text : "",
      created_at:
        typeof payload.created_at === "string" ? payload.created_at : new Date().toISOString(),
      status: typeof payload.status === "string" ? payload.status : "completed",
      speaker_name: typeof payload.speaker_name === "string" ? payload.speaker_name : "",
      source_agent_id:
        typeof payload.source_agent_id === "string" ? payload.source_agent_id : "",
      run_id: typeof payload.run_id === "string" ? payload.run_id : "",
      agent_order: typeof payload.agent_order === "number" ? payload.agent_order : null,
    };
  }
}
