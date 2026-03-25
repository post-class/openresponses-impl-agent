




export function createFrontToolStreamOutput(event, content) {
  return {
    event,
    content,
  };
}




export const StreamOutputStatus = {
  STREAMING: "streaming",
  COMPLETED: "completed",
  ERROR: "error",
};


export function createStreamOutputModel(status, content) {
  return {
    status,
    content,
  };
}


export function createCompletedStreamOutput(content = {}) {
  return createStreamOutputModel(StreamOutputStatus.COMPLETED, content);
}


export function createErrorStreamOutput(content) {
  return createStreamOutputModel(StreamOutputStatus.ERROR, content);
}


export function createStreamingStreamOutput(content) {
  return createStreamOutputModel(StreamOutputStatus.STREAMING, content);
}
