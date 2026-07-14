export interface Message {
  message: string;
}

async function request<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) {
    throw new Error(`Request to ${path} failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export function getHealth(): Promise<Message> {
  return request<Message>("/api/health");
}

export function getHello(name?: string): Promise<Message> {
  const query = name ? `?name=${encodeURIComponent(name)}` : "";
  return request<Message>(`/api/hello${query}`);
}
