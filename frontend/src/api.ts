export type User = {
  id: string;
  name: string;
  role: string;
  centre_id: number;
  cdcs: boolean;
};
export const getToken = () => sessionStorage.getItem("coastal_token") || "";
export async function api<T = any>(path: string, body?: unknown): Promise<T> {
  const r = await fetch("/api/v1" + path, {
    headers: {
      Authorization: "Bearer " + getToken(),
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    ...(body ? { method: "POST", body: JSON.stringify(body) } : {}),
  });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(
      typeof e.detail === "string"
        ? e.detail
        : "Request failed (" + r.status + ")",
    );
  }
  return r.json();
}
export async function stream(
  path: string,
  body: FormData | object,
  onEvent: (e: any) => void,
  options: { sound?: boolean } = {},
) {
  const form = body instanceof FormData;
  const response = await fetch("/api/v1" + path, {
    method: "POST",
    headers: {
      Authorization: "Bearer " + getToken(),
      ...(!form ? { "Content-Type": "application/json" } : {}),
    },
    body: form ? body : JSON.stringify(body),
  });
  if (!response.ok) {
    const e = await response.json().catch(() => ({}));
    throw new Error(e.detail || "Stream request failed");
  }
  const reader = response.body!.getReader(),
    decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";
    for (const part of parts)
      if (part.startsWith("data: ")) {
        const event = JSON.parse(part.slice(6));
        onEvent(event);
        if (event.event === "complete")
          window.dispatchEvent(
            new CustomEvent("coastal-event", {
              detail: { silentSound: options.sound === false },
            }),
          );
        if (event.event === "error")
          window.dispatchEvent(
            new CustomEvent("coastal-error", {
              detail: { silentSound: options.sound === false },
            }),
          );
      }
  }
}
export async function download(path: string, filename: string) {
  const r = await fetch("/api/v1" + path, {
    headers: { Authorization: "Bearer " + getToken() },
  });
  if (!r.ok) throw new Error("Download unavailable (" + r.status + ")");
  const url = URL.createObjectURL(await r.blob());
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
