"use client";

import { z } from "zod";

import { clearStoredTokens, getAccessToken, getRefreshToken, setStoredTokens } from "./auth";
import type {
  AuthResponse,
  BehaviorProfile,
  Goal,
  Habit,
  Intervention,
  LoginPayload,
  MeResponse,
  RefreshPayload,
  RegisterPayload,
  UserSettings,
  UserSettingsUpdate,
} from "./types";

const LOCAL_API_BASE_URL = "http://127.0.0.1:8000";
const REQUEST_TIMEOUT_MS = 10_000;

let inFlightRefresh: Promise<boolean> | null = null;
let meEndpointCache: "/api/v1/me" | "/api/v1/auth/me" | null = null;

const authTokensSchema = z.object({
  access_token: z.string().min(1),
  refresh_token: z.string().min(1),
  token_type: z.string().min(1),
  access_expires_in: z.number().int().positive(),
  refresh_expires_in: z.number().int().positive(),
});

const authResponseSchema = z.object({
  user: z.object({
    id: z.number().int().positive(),
    email: z.string().min(1),
    full_name: z.string().nullable(),
  }),
  tokens: authTokensSchema,
});

export class ApiError extends Error {
  status: number;
  payload: unknown;

  constructor(status: number, message: string, payload: unknown) {
    super(message);
    this.status = status;
    this.payload = payload;
  }
}

function normalizeBaseUrl(url: string): string {
  return url.replace(/\/+$/, "");
}

function isLocalHost(hostname: string): boolean {
  return hostname === "localhost" || hostname === "127.0.0.1";
}

export function getApiBaseUrl(): string {
  const fromEnv = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  if (fromEnv) {
    return normalizeBaseUrl(fromEnv);
  }

  if (typeof window !== "undefined" && isLocalHost(window.location.hostname)) {
    return LOCAL_API_BASE_URL;
  }

  return LOCAL_API_BASE_URL;
}

function buildUrl(path: string): string {
  const baseUrl = getApiBaseUrl();
  return `${baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
}

function buildNetworkError(error: unknown): ApiError {
  return new ApiError(0, "Backend unreachable or CORS misconfiguration", {
    error: error instanceof Error ? error.message : String(error),
  });
}

async function fetchWithTimeout(url: string, init: RequestInit = {}, timeoutMs: number = REQUEST_TIMEOUT_MS): Promise<Response> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    return await fetch(url, {
      ...init,
      signal: controller.signal,
    });
  } catch (error) {
    throw buildNetworkError(error);
  } finally {
    clearTimeout(timeout);
  }
}

async function parseResponsePayload(response: Response): Promise<unknown> {
  if (response.status === 204) {
    return undefined;
  }

  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return response.json();
  }

  const text = await response.text();
  if (!text) {
    return undefined;
  }

  try {
    return JSON.parse(text);
  } catch {
    return { detail: text };
  }
}

async function refreshAccessToken(): Promise<boolean> {
  if (inFlightRefresh) {
    return inFlightRefresh;
  }

  inFlightRefresh = (async () => {
    const refreshToken = getRefreshToken();
    if (!refreshToken) {
      clearStoredTokens();
      return false;
    }

    const payload: RefreshPayload = { refresh_token: refreshToken };
    let response: Response;
    try {
      response = await fetchWithTimeout(buildUrl("/api/v1/auth/refresh"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });
    } catch {
      clearStoredTokens();
      return false;
    }

    const raw = await parseResponsePayload(response);
    if (!response.ok) {
      clearStoredTokens();
      return false;
    }

    const parsed = authResponseSchema.safeParse(raw);
    if (!parsed.success) {
      clearStoredTokens();
      return false;
    }

    setStoredTokens(parsed.data.tokens);
    return true;
  })().finally(() => {
    inFlightRefresh = null;
  });

  return inFlightRefresh;
}

interface RequestOptions {
  auth?: boolean;
  retryOn401?: boolean;
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
  options: RequestOptions = {},
): Promise<T> {
  const headers = new Headers(init.headers ?? {});
  const needsContentType = init.body !== undefined && !(init.body instanceof FormData);

  if (needsContentType && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (options.auth) {
    const accessToken = getAccessToken();
    if (accessToken) {
      headers.set("Authorization", `Bearer ${accessToken}`);
    }
  }

  let response: Response;
  try {
    response = await fetchWithTimeout(buildUrl(path), {
      ...init,
      headers,
    });
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw buildNetworkError(error);
  }

  if (response.status === 401 && options.auth && options.retryOn401 !== false) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      return apiRequest<T>(path, init, { ...options, retryOn401: false });
    }

    clearStoredTokens();
    if (typeof window !== "undefined") {
      window.location.href = "/login";
    }
    throw new ApiError(401, "Unauthorized", undefined);
  }

  const payload = await parseResponsePayload(response);
  if (!response.ok) {
    const message =
      payload && typeof payload === "object" && "detail" in payload
        ? String((payload as { detail: unknown }).detail)
        : `Request failed with status ${response.status}`;
    throw new ApiError(response.status, message, payload);
  }

  return payload as T;
}

export async function registerUser(payload: RegisterPayload): Promise<AuthResponse> {
  const raw = await apiRequest<unknown>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return authResponseSchema.parse(raw);
}

export async function loginUser(payload: LoginPayload): Promise<AuthResponse> {
  const raw = await apiRequest<unknown>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return authResponseSchema.parse(raw);
}

export async function fetchCurrentUser(): Promise<MeResponse> {
  if (meEndpointCache) {
    return apiRequest<MeResponse>(meEndpointCache, { method: "GET" }, { auth: true });
  }

  try {
    const me = await apiRequest<MeResponse>("/api/v1/me", { method: "GET" }, { auth: true });
    meEndpointCache = "/api/v1/me";
    return me;
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      const me = await apiRequest<MeResponse>("/api/v1/auth/me", { method: "GET" }, { auth: true });
      meEndpointCache = "/api/v1/auth/me";
      return me;
    }
    throw error;
  }
}

export function fetchSettings(): Promise<UserSettings> {
  return apiRequest<UserSettings>("/api/v1/settings", { method: "GET" }, { auth: true });
}

export function updateSettings(payload: UserSettingsUpdate): Promise<UserSettings> {
  return apiRequest<UserSettings>(
    "/api/v1/settings",
    {
      method: "PUT",
      body: JSON.stringify(payload),
    },
    { auth: true },
  );
}

export function listGoals(): Promise<Goal[]> {
  return apiRequest<Goal[]>("/api/v1/goals", { method: "GET" }, { auth: true });
}

export function listHabits(): Promise<Habit[]> {
  return apiRequest<Habit[]>("/api/v1/habits", { method: "GET" }, { auth: true });
}

export function fetchBehaviorProfile(): Promise<BehaviorProfile> {
  return apiRequest<BehaviorProfile>("/api/v1/ai/behavior-profile", { method: "GET" }, { auth: true });
}

export function fetchInterventions(): Promise<Intervention[]> {
  return apiRequest<Intervention[]>("/api/v1/ai/interventions", { method: "GET" }, { auth: true });
}

export function runCheckIn(): Promise<Intervention> {
  return apiRequest<Intervention>("/api/v1/ai/check-in/run", { method: "POST" }, { auth: true });
}
