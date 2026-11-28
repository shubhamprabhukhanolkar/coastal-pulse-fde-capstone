import {
  useEffect,
  useRef,
  useState,
  PointerEvent,
  KeyboardEvent,
} from "react";

type Rect = { x: number; y: number; width: number; height: number };
type Interaction = {
  pointer: number;
  x: number;
  y: number;
  origin: Rect;
  kind: "move" | "resize";
};

export function useMovablePanel(open: boolean) {
  const panel = useRef<HTMLElement>(null);
  const [position, setPosition] = useState<Rect | null>(null);
  const interaction = useRef<Interaction | null>(null);
  const frame = useRef<number | null>(null);
  const pending = useRef<Rect | null>(null);

  function bounded(rect: Rect): Rect {
    const width = Math.min(innerWidth, rect.width);
    const height = Math.min(innerHeight - 24, rect.height);
    return {
      width,
      height,
      x: Math.max(0, Math.min(rect.x, innerWidth - width)),
      y: Math.max(0, Math.min(rect.y, innerHeight - height)),
    };
  }
  function current(kind: "move" | "resize"): Rect {
    const box = panel.current!.getBoundingClientRect();
    return bounded({
      x: box.x,
      y: box.y,
      width: box.width,
      height:
        kind === "move" && !position
          ? Math.min(680, innerHeight - 24)
          : box.height,
    });
  }
  // The bottom-left grip keeps the right edge anchored while changing width.
  function resized(origin: Rect, dx: number, dy: number): Rect {
    const right = origin.x + origin.width;
    const minWidth = Math.min(340, innerWidth - 24);
    const width = Math.max(
      Math.min(minWidth, right),
      Math.min(right, origin.width - dx),
    );
    const minHeight = Math.min(360, innerHeight - origin.y);
    const height = Math.max(
      minHeight,
      Math.min(innerHeight - origin.y, origin.height + dy),
    );
    return { x: right - width, y: origin.y, width, height };
  }
  function clear() {
    if (frame.current !== null) cancelAnimationFrame(frame.current);
    frame.current = null;
    pending.current = null;
    interaction.current = null;
  }
  function finish() {
    if (pending.current) setPosition(pending.current);
    clear();
  }
  useEffect(() => {
    if (!open) return;
    const resize = () => {
      clear();
      setPosition((rect) => (rect ? bounded(rect) : null));
    };
    resize();
    window.addEventListener("resize", resize);
    return () => {
      window.removeEventListener("resize", resize);
      clear();
    };
  }, [open]);

  function handlers(kind: "move" | "resize") {
    return {
      onPointerDown: (event: PointerEvent<HTMLButtonElement>) => {
        if (event.button !== 0) return;
        const origin = current(kind);
        interaction.current = {
          pointer: event.pointerId,
          x: event.clientX,
          y: event.clientY,
          origin,
          kind,
        };
        setPosition(origin);
        event.currentTarget.setPointerCapture(event.pointerId);
        event.preventDefault();
      },
      onPointerMove: (event: PointerEvent<HTMLButtonElement>) => {
        const active = interaction.current;
        if (!active || active.pointer !== event.pointerId) return;
        const dx = event.clientX - active.x,
          dy = event.clientY - active.y;
        pending.current =
          active.kind === "resize"
            ? resized(active.origin, dx, dy)
            : bounded({
                ...active.origin,
                x: active.origin.x + dx,
                y: active.origin.y + dy,
              });
        if (frame.current === null)
          frame.current = requestAnimationFrame(() => {
            frame.current = null;
            if (pending.current) setPosition(pending.current);
          });
      },
      onPointerUp: finish,
      onPointerCancel: finish,
      onLostPointerCapture: finish,
      onKeyDown: (event: KeyboardEvent<HTMLButtonElement>) => {
        const steps: Record<string, [number, number]> = {
          ArrowLeft: [-20, 0],
          ArrowRight: [20, 0],
          ArrowUp: [0, -20],
          ArrowDown: [0, 20],
        };
        const step = steps[event.key];
        if (!step) return;
        event.preventDefault();
        const origin = current(kind);
        setPosition(
          kind === "resize"
            ? resized(origin, ...step)
            : bounded({
                ...origin,
                x: origin.x + step[0],
                y: origin.y + step[1],
              }),
        );
      },
    };
  }
  return {
    panel,
    position,
    reset: () => {
      clear();
      setPosition(null);
    },
    handle: handlers("move"),
    resizeHandle: handlers("resize"),
  };
}
