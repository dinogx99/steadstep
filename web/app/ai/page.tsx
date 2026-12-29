"use client";

import { useEffect, useMemo, useState } from "react";

import { Protected } from "../../components/Protected";
import { useLocale } from "../../components/AppProviders";
import { ApiError, fetchBehaviorProfile, fetchInterventions, runCheckIn } from "../../lib/api";
import type { BehaviorProfile, Intervention } from "../../lib/types";

function formatDateTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return date.toLocaleString();
}

export default function AiPage() {
  const { t } = useLocale();
  const [profile, setProfile] = useState<BehaviorProfile | null>(null);
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const completionHints = useMemo(() => {
    if (!profile?.flags) {
      return [];
    }
    const keys = ["completion_rate_7d", "completion_rate_30d", "session_regularity_score", "procrastination_index"];
    return keys
      .filter((key) => profile.flags[key] !== undefined)
      .map((key) => `${key}: ${String(profile.flags[key])}`);
  }, [profile]);

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [nextProfile, nextInterventions] = await Promise.all([fetchBehaviorProfile(), fetchInterventions()]);
      setProfile(nextProfile);
      setInterventions(nextInterventions);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError(t("authErrorDefault"));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const run = async () => {
    setRunning(true);
    setError(null);
    try {
      await runCheckIn();
      await loadAll();
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError(t("authErrorDefault"));
      }
    } finally {
      setRunning(false);
    }
  };

  return (
    <Protected>
      <section className="grid gap-4">
        <header className="rounded-2xl border border-slate-200 bg-white p-6">
          <h1 className="text-2xl font-bold text-slate-900">{t("aiTitle")}</h1>
          <p className="mt-1 text-sm text-slate-600">{t("aiSubtitle")}</p>
          <button
            type="button"
            onClick={run}
            disabled={running}
            className="mt-4 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-70"
          >
            {running ? t("runningCheckIn") : t("runCheckIn")}
          </button>
        </header>

        {loading ? <div className="rounded-xl bg-white p-4 text-sm text-slate-600">{t("loading")}</div> : null}
        {error ? <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div> : null}

        {profile ? (
          <article className="rounded-2xl border border-slate-200 bg-white p-5">
            <h2 className="text-lg font-bold text-slate-900">{t("behaviorProfileTitle")}</h2>
            <dl className="mt-4 grid gap-3 text-sm text-slate-700 md:grid-cols-2">
              <div>
                <dt className="font-semibold text-slate-500">{t("streakGoal")}</dt>
                <dd>{profile.streak_goal_days}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">{t("streakHabit")}</dt>
                <dd>{profile.streak_habit_days}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">{t("inactivityDays")}</dt>
                <dd>{profile.inactivity_days}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">{t("riskLevel")}</dt>
                <dd>{profile.risk_level}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">{t("avgHour")}</dt>
                <dd>{profile.avg_completion_hour_local ?? "-"}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">{t("flags")}</dt>
                <dd>{completionHints.length ? completionHints.join(" | ") : "-"}</dd>
              </div>
            </dl>
          </article>
        ) : null}

        <article className="rounded-2xl border border-slate-200 bg-white p-5">
          <h2 className="text-lg font-bold text-slate-900">{t("interventionsTitle")}</h2>
          {interventions.length === 0 ? (
            <p className="mt-3 text-sm text-slate-600">{t("noInterventions")}</p>
          ) : (
            <div className="mt-4 grid gap-3">
              {interventions.map((item) => (
                <div key={item.id} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <h3 className="text-base font-semibold text-slate-900">{item.title}</h3>
                  <p className="mt-2 text-sm text-slate-700">{item.message}</p>
                  <dl className="mt-3 grid gap-2 text-xs text-slate-600 md:grid-cols-2">
                    <div>
                      <dt className="font-semibold">{t("interventionType")}</dt>
                      <dd>{item.type}</dd>
                    </div>
                    <div>
                      <dt className="font-semibold">{t("interventionTone")}</dt>
                      <dd>{item.tone}</dd>
                    </div>
                    <div>
                      <dt className="font-semibold">{t("interventionPattern")}</dt>
                      <dd>{item.pattern ?? "-"}</dd>
                    </div>
                    <div>
                      <dt className="font-semibold">{t("interventionScheduled")}</dt>
                      <dd>{formatDateTime(item.scheduled_for)}</dd>
                    </div>
                    <div>
                      <dt className="font-semibold">{t("interventionDecided")}</dt>
                      <dd>{formatDateTime(item.decided_at)}</dd>
                    </div>
                  </dl>
                </div>
              ))}
            </div>
          )}
        </article>
      </section>
    </Protected>
  );
}
