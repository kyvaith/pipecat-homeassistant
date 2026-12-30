export const runtimeStepOrder = [
  "transport", "memory", "vad", "stt", "llm", "web_search", "tools", "flow", "tts", "output",
];

// A palette click uses runtime order. An explicit drop keeps its chosen slot.
export function defaultInsertIndex(steps, kind) {
  const rank = runtimeStepOrder.indexOf(kind);
  if (rank < 0) return steps.length;
  const later = steps.findIndex((step) => runtimeStepOrder.indexOf(step.kind) > rank);
  return later < 0 ? steps.length : later;
}
