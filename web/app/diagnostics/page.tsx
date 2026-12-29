"use client";

import { useEffect, useState } from "react";

import { getApiBaseUrl } from "../../lib/api";
import { getAccessToken } from "../../lib/auth";

const REQUEST_TIMEOUT_MS = 10_000;

interface DiagnosticResult {
  label: string;
  url: string;
  status: number | null;
  ok: boolean;
  body: string;
}

async function runRequest(url: string, token?: string): Promise<DiagnosticResult> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const headers: Record<string, string> = {};
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(url, {
      method: "GET",
      headers,
      signal: controller.signal,
    });

    const bodyText = await response.text();
    return {
      label: "",
      url,
      status: response.status,
      ok: response.ok,
      body: bodyText || "(empty body)",
    };
  } catch (error) {
    return {
      label: "",
      url,
      status: null,
      ok: false,
      body: `Backend unreachable or CORS misconfiguration: ${error instanceof Error ? error.message : String(error)}`,
    };
  } finally {
    clearTimeout(timeout);
  }
}

export default function DiagnosticsPage() {
  const [apiBaseUrl, setApiBaseUrl] = useState<string>("");
  const [health, setHealth] = useState<DiagnosticResult | null>(null);
  const [authMe, setAuthMe] = useState<DiagnosticResult | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    const run = async () => {
      setLoading(true);
      const base = getApiBaseUrl();
      setApiBaseUrl(base);

      const healthResult = await runRequest(`${base}/healthz`);
      healthResult.label = "GET /healthz";

      const token = getAccessToken();
      let authResult: DiagnosticResult;
      if (token) {
        authResult = await runRequest(`${base}/api/v1/auth/me`, token);
        authResult.label = "GET /api/v1/auth/me";
      } else {
        authResult = {
          label: "GET /api/v1/auth/me",
          url: `${base}/api/v1/auth/me`,
          status: null,
          ok: false,
          body: "Skipped: no access token in localStorage",
        };
      }

      if (!cancelled) {
        setHealth(healthResult);
        setAuthMe(authResult);
        setLoading(false);
      }
    };

    void run();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section className="grid gap-4">
      <header className="rounded-2xl border border-slate-200 bg-white p-6">
        <h1 className="text-2xl font-bold text-slate-900">Diagnostics</h1>
        <p className="mt-1 text-sm text-slate-600">Frontend runtime checks for API reachability and auth.</p>
      </header>

      <article className="rounded-2xl border border-slate-200 bg-white p-5">
        <h2 className="text-lg font-semibold text-slate-900">API Base URL</h2>
        <p className="mt-2 break-all rounded-lg bg-slate-100 p-3 font-mono text-sm text-slate-800">{apiBaseUrl || "(resolving...)"}</p>
      </article>

      {loading ? <div className="rounded-xl bg-white p-6 text-sm text-slate-600">Loading diagnostics...</div> : null}

      {health ? (
        <article className="rounded-2xl border border-slate-200 bg-white p-5">
          <h2 className="text-lg font-semibold text-slate-900">{health.label}</h2>
          <p className="mt-2 text-sm text-slate-700">URL: {health.url}</p>
          <p className="mt-1 text-sm text-slate-700">Status: {health.status ?? "network error"}</p>
          <p className="mt-1 text-sm text-slate-700">OK: {String(health.ok)}</p>
          <pre className="mt-3 rounded-lg bg-slate-100 p-3 text-xs text-slate-800">{health.body}</pre>
        </article>
      ) : null}

      {authMe ? (
        <article className="rounded-2xl border border-slate-200 bg-white p-5">
          <h2 className="text-lg font-semibold text-slate-900">{authMe.label}</h2>
          <p className="mt-2 text-sm text-slate-700">URL: {authMe.url}</p>
          <p className="mt-1 text-sm text-slate-700">Status: {authMe.status ?? "network error"}</p>
          <p className="mt-1 text-sm text-slate-700">OK: {String(authMe.ok)}</p>
          <pre className="mt-3 rounded-lg bg-slate-100 p-3 text-xs text-slate-800">{authMe.body}</pre>
        </article>
      ) : null}
    </section>
  );
}
