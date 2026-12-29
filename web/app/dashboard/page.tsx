"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Protected } from "../../components/Protected";
import { useLocale } from "../../components/AppProviders";
import { ApiError, fetchCurrentUser, listGoals, listHabits } from "../../lib/api";
import type { MeResponse } from "../../lib/types";

export default function DashboardPage() {
  const { t } = useLocale();
  const [me, setMe] = useState<MeResponse | null>(null);
  const [goalCount, setGoalCount] = useState(0);
  const [habitCount, setHabitCount] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    const load = async () => {
      setLoading(true);
      setError(null);
      try {
        const [meData, goals, habits] = await Promise.all([fetchCurrentUser(), listGoals(), listHabits()]);
        if (!active) {
          return;
        }
        setMe(meData);
        setGoalCount(goals.length);
        setHabitCount(habits.length);
      } catch (err) {
        if (!active) {
          return;
        }
        if (err instanceof ApiError) {
          setError(err.message);
        } else {
          setError(t("authErrorDefault"));
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    void load();
    return () => {
      active = false;
    };
  }, [t]);

  return (
    <Protected>
      <section className="grid gap-4">
        <header className="rounded-2xl border border-slate-200 bg-white p-6">
          <h1 className="text-2xl font-bold text-slate-900">{t("dashboardTitle")}</h1>
          <p className="mt-1 text-sm text-slate-600">{t("dashboardSubtitle")}</p>
        </header>

        {loading ? <div className="rounded-xl bg-white p-4 text-sm text-slate-600">{t("loading")}</div> : null}
        {error ? <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div> : null}

        {!loading && !error ? (
          <>
            <div className="grid gap-4 md:grid-cols-3">
              <article className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="text-xs uppercase tracking-wider text-slate-500">{t("planLabel")}</p>
                <p className="mt-2 text-2xl font-bold text-slate-900">{me?.subscription_tier ?? "-"}</p>
              </article>

              <article className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="text-xs uppercase tracking-wider text-slate-500">{t("goalsLabel")}</p>
                <p className="mt-2 text-2xl font-bold text-slate-900">{goalCount}</p>
              </article>

              <article className="rounded-2xl border border-slate-200 bg-white p-5">
                <p className="text-xs uppercase tracking-wider text-slate-500">{t("habitsLabel")}</p>
                <p className="mt-2 text-2xl font-bold text-slate-900">{habitCount}</p>
              </article>
            </div>

            <div className="flex flex-wrap gap-3">
              <Link
                href="/ai"
                className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700"
              >
                {t("openAI")}
              </Link>
              <Link
                href="/settings"
                className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
              >
                {t("openSettings")}
              </Link>
            </div>
          </>
        ) : null}
      </section>
    </Protected>
  );
}
