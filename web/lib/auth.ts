"use client";

import type { AuthTokens } from "./types";

const TOKEN_STORAGE_KEY = "steadstep.tokens";
export const AUTH_CHANGED_EVENT = "steadstep:auth-changed";

function canUseStorage(): boolean {
  return typeof window !== "undefined" && typeof window.localStorage !== "undefined";
}

function notifyAuthChanged(): void {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(AUTH_CHANGED_EVENT));
  }
}

export function getStoredTokens(): AuthTokens | null {
  if (!canUseStorage()) {
    return null;
  }

  const raw = window.localStorage.getItem(TOKEN_STORAGE_KEY);
  if (!raw) {
    return null;
  }

  try {
    const parsed = JSON.parse(raw) as AuthTokens;
    if (!parsed.access_token || !parsed.refresh_token) {
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

export function setStoredTokens(tokens: AuthTokens): void {
  if (!canUseStorage()) {
    return;
  }
  window.localStorage.setItem(TOKEN_STORAGE_KEY, JSON.stringify(tokens));
  notifyAuthChanged();
}

export function clearStoredTokens(): void {
  if (!canUseStorage()) {
    return;
  }
  window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  notifyAuthChanged();
}

export function getAccessToken(): string | null {
  return getStoredTokens()?.access_token ?? null;
}

export function getRefreshToken(): string | null {
  return getStoredTokens()?.refresh_token ?? null;
}

export function hasSessionTokens(): boolean {
  const tokens = getStoredTokens();
  return Boolean(tokens?.access_token && tokens?.refresh_token);
}
