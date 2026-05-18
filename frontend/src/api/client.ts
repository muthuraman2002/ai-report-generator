import { useSessionStore } from '../stores/sessionStore';

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? '/api/v1';

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public code?: string
  ) {
    super(message);
  }
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = useSessionStore.getState().token;
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  const response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(body.message ?? 'Request failed', response.status, body.code);
  }
  return response.json() as Promise<T>;
}

export function streamChat(
  conversationId: string,
  message: string,
  onToken: (token: string) => void,
  onError: (message: string) => void,
  onDone: () => void
) {
  const token = useSessionStore.getState().token;
  const controller = new AbortController();
  fetch(`${API_BASE}/chat/${conversationId}/stream`, {
    method: 'POST',
    signal: controller.signal,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    body: JSON.stringify({ message, use_rag: true })
  })
    .then(async (response) => {
      if (!response.ok || !response.body) {
        throw new Error(`Streaming failed with status ${response.status}`);
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split('\n\n');
        buffer = events.pop() ?? '';
        for (const event of events) {
          const dataLine = event.split('\n').find((line) => line.startsWith('data: '));
          const eventLine = event.split('\n').find((line) => line.startsWith('event: '));
          if (!dataLine) continue;
          const payload = JSON.parse(dataLine.replace('data: ', ''));
          if (eventLine?.includes('token')) onToken(payload.token);
          if (eventLine?.includes('error')) onError(payload.message);
          if (eventLine?.includes('done')) onDone();
        }
      }
      onDone();
    })
    .catch((error: Error) => {
      if (error.name !== 'AbortError') onError(error.message);
    });
  return () => controller.abort();
}
