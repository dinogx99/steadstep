"use client";

import { FormEvent, useEffect, useState } from "react";

import { Protected } from "../../components/Protected";
import { useLocale } from "../../components/AppProviders";
import { ApiError, fetchSettings, updateSettings } from "../../lib/api";
import type { Locale, PreferredTone, UserSettings } from "../../lib/types";

interface SettingsFormState {
  locale: Locale;
  timezone: string;
  preferred_tone: PreferredTone;
  quiet_hours_start: string;
  quiet_hours_end: string;
}

function toFormState(settings: UserSettings): SettingsFormState {
  return {
    locale: settings.locale,
    timezone: settings.timezone,
    preferred_tone: settings.preferred_tone,
    quiet_hours_start: settings.quiet_hours_start ?? "",
    quiet_hours_end: settings.quiet_hours_end ?? "",
  };
}

export default function SettingsPage() {
  const { t, setLocale } = useLocale();
  const [form, setForm] = useState<SettingsFormState | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    let active = true;

    const load = async () => {
      setLoading(true);
      setError(null);
      try {
        const settings = await fetchSettings();
        if (!active) {
          return;
        }
        setForm(toFormState(settings));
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

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!form) {
      return;
    }
    setSaving(true);
    setError(null);
    setSaved(false);

    try {
      const updated = await updateSettings({
        locale: form.locale,
        timezone: form.timezone.trim() || "UTC",
        preferred_tone: form.preferred_tone,
        quiet_hours_start: form.quiet_hours_start || null,
        quiet_hours_end: form.quiet_hours_end || null,
      });
      setForm(toFormState(updated));
      setLocale(updated.locale);
      setSaved(true);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError(t("authErrorDefault"));
      }
    } finally {
      setSaving(false);
    }
  };

  return (
    <Protected>
      <section className="grid gap-4">
        <header className="rounded-2xl border border-slate-200 bg-white p-6">
          <h1 className="text-2xl font-bold text-slate-900">{t("settingsTitle")}</h1>
          <p className="mt-1 text-sm text-slate-600">{t("settingsSubtitle")}</p>
        </header>

        {loading ? <div className="rounded-xl bg-white p-4 text-sm text-slate-600">{t("loading")}</div> : null}
        {error ? <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">{error}</div> : null}
        {saved ? <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700">{t("saved")}</div> : null}

        {form ? (
          <form className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-6" onSubmit={submit}>
            <label className="grid gap-1 text-sm text-slate-700">
              <span>{t("localeLabel")}</span>
              <select
                className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 focus:ring-2"
                value={form.locale}
                onChange={(event) => setForm((prev) => (prev ? { ...prev, locale: event.target.value as Locale } : prev))}
              >
                <option value="en">English</option>
                <option value="ar">Arabic</option>
              </select>
            </label>

            <label className="grid gap-1 text-sm text-slate-700">
              <span>{t("timezoneLabel")}</span>
              <input
                className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 focus:ring-2"
                type="text"
                required
                value={form.timezone}
                onChange={(event) => setForm((prev) => (prev ? { ...prev, timezone: event.target.value } : prev))}
              />
            </label>

            <label className="grid gap-1 text-sm text-slate-700">
              <span>{t("toneLabel")}</span>
              <select
                className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 focus:ring-2"
                value={form.preferred_tone}
                onChange={(event) =>
                  setForm((prev) => (prev ? { ...prev, preferred_tone: event.target.value as PreferredTone } : prev))
                }
              >
                <option value="supportive">{t("toneSupportive")}</option>
                <option value="strict">{t("toneStrict")}</option>
                <option value="calm">{t("toneCalm")}</option>
                <option value="humorous">{t("toneHumorous")}</option>
              </select>
            </label>

            <div className="grid gap-4 md:grid-cols-2">
              <label className="grid gap-1 text-sm text-slate-700">
                <span>{t("quietStartLabel")}</span>
                <input
                  className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 focus:ring-2"
                  type="time"
                  value={form.quiet_hours_start}
                  onChange={(event) =>
                    setForm((prev) => (prev ? { ...prev, quiet_hours_start: event.target.value } : prev))
                  }
                />
              </label>

              <label className="grid gap-1 text-sm text-slate-700">
                <span>{t("quietEndLabel")}</span>
                <input
                  className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 focus:ring-2"
                  type="time"
                  value={form.quiet_hours_end}
                  onChange={(event) => setForm((prev) => (prev ? { ...prev, quiet_hours_end: event.target.value } : prev))}
                />
              </label>
            </div>

            <button
              className="w-fit rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-70"
              type="submit"
              disabled={saving}
            >
              {saving ? t("saving") : t("saveSettings")}
            </button>
          </form>
        ) : null}
      </section>
    </Protected>
  );
}
