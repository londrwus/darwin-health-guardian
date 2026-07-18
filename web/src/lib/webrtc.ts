// Browser voice calling — our backend mints an ephemeral OpenAI Realtime
// client secret, then we open a WebRTC session straight to OpenAI and play
// the remote audio track. Defensive by design: any failure rejects cleanly
// (nothing left running) so the screen can show a friendly fallback message.
import { api } from "./api";

export interface BrowserCall {
  stop: () => void;
}

/** Pull the ephemeral client secret out of whatever shape the server returns. */
function findSecret(token: unknown): string | null {
  if (!token || typeof token !== "object") return null;
  const t = token as Record<string, unknown>;
  for (const key of ["client_secret", "value", "ephemeral_key", "token"]) {
    const v = t[key];
    if (typeof v === "string" && v) return v;
    if (v && typeof v === "object") {
      const inner = (v as Record<string, unknown>).value;
      if (typeof inner === "string" && inner) return inner;
    }
  }
  return null;
}

export async function startBrowserCall(
  userId: number,
  /** Called once if the live call drops on its own (not on manual stop). */
  onEnd?: () => void,
): Promise<BrowserCall> {
  // 1) Ephemeral secret from our server (throws ApiError on 502 etc.).
  const token = await api.webrtcToken(userId);
  const secret = findSecret(token);
  if (!secret) throw new Error("No voice token in the server reply.");

  if (
    typeof RTCPeerConnection === "undefined" ||
    !navigator.mediaDevices?.getUserMedia
  ) {
    throw new Error("This browser can't make voice calls.");
  }

  // 2) Microphone + peer connection + hidden audio sink for the agent's voice.
  const mic = await navigator.mediaDevices.getUserMedia({ audio: true });
  const pc = new RTCPeerConnection();
  const audio = document.createElement("audio");
  audio.autoplay = true;

  const stop = () => {
    pc.onconnectionstatechange = null;
    try {
      mic.getTracks().forEach((t) => t.stop());
    } catch { /* already stopped */ }
    try {
      pc.close();
    } catch { /* already closed */ }
    try {
      audio.srcObject = null;
      audio.remove();
    } catch { /* already detached */ }
  };

  try {
    pc.ontrack = (e) => {
      audio.srcObject = e.streams[0] ?? new MediaStream([e.track]);
    };
    mic.getTracks().forEach((t) => pc.addTrack(t, mic));
    document.body.appendChild(audio);

    // 3) SDP offer → OpenAI Realtime → answer.
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    const model = typeof (token as Record<string, unknown>).model === "string"
      ? `?model=${encodeURIComponent((token as Record<string, string>).model)}`
      : "";
    const res = await fetch(`https://api.openai.com/v1/realtime/calls${model}`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${secret}`,
        "Content-Type": "application/sdp",
      },
      body: offer.sdp ?? "",
    });
    if (!res.ok) throw new Error(`Voice service refused the call (${res.status}).`);
    await pc.setRemoteDescription({ type: "answer", sdp: await res.text() });
    // If the live call drops, release the microphone and let the UI know.
    pc.onconnectionstatechange = () => {
      if (pc.connectionState === "failed" || pc.connectionState === "closed") {
        stop();
        onEnd?.();
      }
    };
    return { stop };
  } catch (err) {
    stop();
    throw err;
  }
}
