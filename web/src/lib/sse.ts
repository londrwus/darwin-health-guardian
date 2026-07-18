// SSE helper for the narrative stream.
// Wire format (from app/predict/narrate.py):
//   event: field     data: {"field":"headline"|"action"|"narrative"|"clinician_note","text":"<delta>"}
//   event: complete  data: {headline, action, narrative, clinician_note}
// Cache hit: a single `complete` event may arrive with NO prior `field` events.
import type { Narrative, NarrativeField } from "./types";

export interface NarrativeStreamHandlers {
  onDelta: (field: NarrativeField, text: string) => void;
  onComplete: (full: Narrative) => void;
  onError: (err: Event) => void;
}

export function openNarrativeStream(
  url: string,
  handlers: NarrativeStreamHandlers,
): () => void {
  const source = new EventSource(url);

  source.addEventListener("field", (ev) => {
    try {
      const { field, text } = JSON.parse((ev as MessageEvent).data);
      handlers.onDelta(field as NarrativeField, text);
    } catch {
      /* malformed delta — skip */
    }
  });

  source.addEventListener("complete", (ev) => {
    try {
      handlers.onComplete(JSON.parse((ev as MessageEvent).data) as Narrative);
    } catch {
      /* ignore */
    }
    source.close();
  });

  source.onerror = (err) => {
    handlers.onError(err);
    source.close();
  };

  return () => source.close();
}
