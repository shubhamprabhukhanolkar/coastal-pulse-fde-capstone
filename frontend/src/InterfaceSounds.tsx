import { useEffect, useState } from "react";
import { Volume2, VolumeX } from "lucide-react";

type Cue =
  | "click"
  | "switch"
  | "navigate"
  | "success"
  | "error"
  | "pipeline-start"
  | "pipeline-stage"
  | "pipeline-critic"
  | "pipeline-blocked"
  | "pipeline-retry"
  | "pipeline-complete";
const NOTES: Record<Cue, number[]> = {
  click: [720],
  switch: [620, 840],
  navigate: [440, 660],
  success: [660, 880, 1100],
  error: [400, 280],
  "pipeline-start": [392, 588],
  "pipeline-stage": [523],
  "pipeline-critic": [784, 1047],
  "pipeline-blocked": [330, 247],
  "pipeline-retry": [440, 494],
  "pipeline-complete": [659, 831, 988],
};
let audio: AudioContext | undefined;
let allowed = false;
let lastPlayed = 0;
let lastCue: Cue | undefined;
let lastPipelineCue = 0;
const active = new Set<GainNode>();

function silence() {
  if (!audio) return;
  for (const gain of active) {
    gain.gain.cancelScheduledValues(audio.currentTime);
    gain.gain.setTargetAtTime(0, audio.currentTime, 0.005);
  }
}

async function cue(kind: Cue) {
  if (document.hidden) return;
  if (!allowed || (lastCue === kind && Date.now() - lastPlayed < 65)) return;
  lastPlayed = Date.now();
  lastCue = kind;
  try {
    // One context, unlocked by an intentional interaction. No media downloads.
    audio ??= new AudioContext();
    if (audio.state === "suspended") await audio.resume();
    if (!allowed || audio.state !== "running") return;
    const time = audio.currentTime;
    const duration =
      kind === "pipeline-stage" ? 0.065 : kind === "click" ? 0.055 : 0.13;
    NOTES[kind].forEach((frequency, index) => {
      const start = time + index * 0.045;
      const oscillator = audio!.createOscillator();
      const gain = audio!.createGain();
      oscillator.type = "sine";
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(0, start);
      gain.gain.linearRampToValueAtTime(
        kind.startsWith("pipeline-") ? 0.014 : 0.025,
        start + 0.006,
      );
      gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
      oscillator.connect(gain);
      gain.connect(audio!.destination);
      active.add(gain);
      oscillator.onended = () => {
        active.delete(gain);
        gain.disconnect();
        oscillator.disconnect();
      };
      oscillator.start(start);
      oscillator.stop(start + duration + 0.01);
    });
  } catch {
    /* Audio support and autoplay restrictions must never interrupt the UI. */
  }
}

export function playPipelineCue(
  kind: "start" | "stage" | "critic" | "blocked" | "retry" | "complete",
) {
  if (!allowed || document.hidden) return;
  const current = Date.now();
  if (kind === "stage" && current - lastPipelineCue < 180) return;
  lastPipelineCue = current;
  window.dispatchEvent(
    new CustomEvent("coastal-pipeline-cue", { detail: { kind } }),
  );
  void cue(`pipeline-${kind}`);
}

export function InterfaceSounds() {
  const [enabled, setEnabled] = useState(() => {
    try {
      return (
        localStorage.getItem("coastal_ui_sounds") === "true" ||
        (localStorage.getItem("coastal_ui_sounds") === null &&
          localStorage.getItem("coastal_chimes") === "true")
      );
    } catch {
      return false;
    }
  });
  useEffect(() => {
    allowed = enabled;
    try {
      localStorage.setItem("coastal_ui_sounds", String(enabled));
    } catch {
      /* Optional preference storage. */
    }
    if (!enabled) silence();
  }, [enabled]);
  useEffect(() => {
    const click = (event: MouseEvent) => {
      const element = event.target instanceof Element ? event.target : null;
      if (!element || element.closest("[data-sound-control]")) return;
      if (element.closest("a[href]")) {
        if (allowed) {
          void cue("navigate");
        }
        return;
      }
      const control = element.closest(
        'button,summary,[role="button"],[role="tab"]',
      );
      if (!control || control.matches(':disabled,[aria-disabled="true"]'))
        return;
      void cue(
        control.matches('[role="switch"],[role="tab"],[aria-pressed]')
          ? "switch"
          : "click",
      );
    };
    const change = (event: Event) => {
      const target = event.target;
      if (
        target instanceof Element &&
        target.matches(
          'select,input[type="checkbox"],input[type="radio"],input[type="range"]',
        ) &&
        !target.closest("[data-sound-control]")
      )
        void cue("switch");
    };
    const focus = (event: FocusEvent) => {
      if (
        event.target instanceof Element &&
        event.target.matches(
          'textarea,input:not([type]),input[type="text"],input[type="search"]',
        )
      )
        void cue("click");
    };
    const success = (event: Event) => {
      if (event instanceof CustomEvent && event.detail?.silentSound) return;
      void cue("success");
    };
    const error = (event: Event) => {
      if (event instanceof CustomEvent && event.detail?.silentSound) return;
      void cue("error");
    };
    document.addEventListener("click", click);
    document.addEventListener("change", change);
    document.addEventListener("focusin", focus);
    window.addEventListener("coastal-event", success);
    window.addEventListener("coastal-error", error);
    return () => {
      document.removeEventListener("click", click);
      document.removeEventListener("change", change);
      document.removeEventListener("focusin", focus);
      window.removeEventListener("coastal-event", success);
      window.removeEventListener("coastal-error", error);
      allowed = false;
      silence();
    };
  }, []);
  return (
    <button
      type="button"
      className={"interface-sound-toggle " + (enabled ? "enabled" : "")}
      role="switch"
      aria-label="Interface sounds"
      aria-checked={enabled}
      title={enabled ? "Turn interface sounds off" : "Turn interface sounds on"}
      data-sound-control
      onClick={() => {
        const next = !enabled;
        allowed = next;
        setEnabled(next);
        if (next) void cue("switch");
        else silence();
      }}
    >
      {enabled ? <Volume2 size={17} /> : <VolumeX size={17} />}
      <span>Sound {enabled ? "on" : "off"}</span>
    </button>
  );
}
