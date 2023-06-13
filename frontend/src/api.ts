export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type Link = {
  code: string;
  short_url: string;
  target_url: string;
  created_at: string;
  expires_at: string | null;
  clicks: number;
};

export type LinkStats = Link & {
  daily: { date: string; clicks: number }[];
  top_referrers: [string, number][];
};

export type NewLink = { url: string; alias?: string; expires_at?: string };

const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = typeof body.detail === "string" ? body.detail : "Invalid input";
    throw new Error(detail);
  }
  return response.status === 204 ? (undefined as T) : response.json();
};

export const api = {
  list: () => request<Link[]>("/api/links"),
  create: (data: NewLink) => request<Link>("/api/links", { method: "POST", body: JSON.stringify(data) }),
  stats: (code: string) => request<LinkStats>(`/api/links/${code}/stats`),
  remove: (code: string) => request<void>(`/api/links/${code}`, { method: "DELETE" }),
  qrUrl: (code: string) => `${API_URL}/api/links/${code}/qr`,
};
