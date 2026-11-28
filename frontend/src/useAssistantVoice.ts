import { useEffect, useRef, useState } from "react";

type Recognition = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult:
    | ((event: {
        results: ArrayLike<ArrayLike<{ transcript: string }>>;
      }) => void)
    | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
};
type VoiceWindow = Window & {
  SpeechRecognition?: new () => Recognition;
  webkitSpeechRecognition?: new () => Recognition;
};

// Speech is shared with the existing audio brief. Only one voice activity runs.
export function stopVoice() {
  window.dispatchEvent(new Event("coastal-voice-stop"));
  window.speechSynthesis?.cancel();
}

export function useAssistantVoice(setDraft: (text: string) => void) {
  const [listening, setListening] = useState(false);
  const [reading, setReading] = useState<number | null>(null);
  const [notice, setNotice] = useState("");
  const recognition = useRef<Recognition | null>(null);
  const utterance = useRef<SpeechSynthesisUtterance | null>(null);
  const voiceWindow = window as VoiceWindow;
  const RecognitionClass =
    voiceWindow.SpeechRecognition || voiceWindow.webkitSpeechRecognition;
  const canRead =
    "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;

  useEffect(() => {
    const stop = () => {
      const current = recognition.current;
      recognition.current = null;
      if (current) {
        current.onresult = current.onerror = current.onend = null;
        current.abort();
      }
      utterance.current = null;
      setListening(false);
      setReading(null);
      setNotice("");
    };
    const hide = () => {
      if (document.hidden) stopVoice();
    };
    window.addEventListener("coastal-voice-stop", stop);
    document.addEventListener("visibilitychange", hide);
    return () => {
      stop();
      window.speechSynthesis?.cancel();
      window.removeEventListener("coastal-voice-stop", stop);
      document.removeEventListener("visibilitychange", hide);
    };
  }, []);

  function dictate(draft: string) {
    if (listening) {
      // Keep receiving the final recognition result after the user stops.
      recognition.current?.stop();
      return;
    }
    stopVoice();
    setNotice("");
    if (!RecognitionClass) return;
    const current = new RecognitionClass();
    recognition.current = current;
    current.lang = navigator.language || "en-IN";
    current.continuous = false;
    current.interimResults = true;
    const prefix = draft.trimEnd();
    current.onresult = (event) => {
      if (recognition.current !== current) return;
      const transcript = Array.from(
        event.results,
        (result) => result[0].transcript,
      ).join(" ");
      setDraft((prefix + (prefix ? " " : "") + transcript).slice(0, 3000));
    };
    current.onerror = ({ error }) => {
      if (recognition.current !== current || error === "aborted") return;
      setNotice(
        error === "not-allowed" || error === "service-not-allowed"
          ? "Microphone access was denied. Allow it in your browser, or type your question."
          : error === "no-speech"
            ? "No speech detected. Try again, or type your question."
            : "Dictation is unavailable. Check your microphone and connection, or type your question.",
      );
    };
    current.onend = () => {
      if (recognition.current !== current) return;
      recognition.current = null;
      setListening(false);
    };
    try {
      current.start();
      setListening(true);
    } catch {
      recognition.current = null;
      setNotice("Could not start dictation. Try again, or type your question.");
    }
  }

  function read(index: number, text: string) {
    const wasReading = reading === index;
    stopVoice();
    setNotice("");
    if (wasReading || !canRead) return;
    const speech = new SpeechSynthesisUtterance(text);
    const voices = window.speechSynthesis.getVoices();
    const local =
      voices.find((v) => v.localService && v.lang === navigator.language) ||
      voices.find((v) => v.localService && v.lang.startsWith("en"));
    if (local) speech.voice = local;
    speech.lang = local?.lang || navigator.language || "en-IN";
    speech.onend = () => {
      if (utterance.current === speech) setReading(null);
    };
    speech.onerror = (event) => {
      if (utterance.current !== speech) return;
      setReading(null);
      if (event.error !== "canceled" && event.error !== "interrupted")
        setNotice(
          "Read aloud is unavailable. You can still read the answer in chat.",
        );
    };
    utterance.current = speech;
    setReading(index);
    window.speechSynthesis.speak(speech);
  }
  return {
    listening,
    reading,
    notice,
    dictate,
    read,
    canRead,
    canDictate: !!RecognitionClass,
  };
}
