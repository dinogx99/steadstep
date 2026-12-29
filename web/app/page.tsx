"use client";

import Link from "next/link";

import { useLocale } from "../components/AppProviders";

export default function LandingPage() {
  const { t } = useLocale();

  return (
    <section className="grid gap-6">
      <div className="rounded-3xl border border-emerald-100 bg-white p-8 shadow-sm md:p-12">
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-700">{t("appName")}</p>
        <h1 className="mt-4 text-3xl font-extrabold leading-tight text-slate-900 md:text-5xl">{t("appTagline")}</h1>
        <p className="mt-4 max-w-3xl text-base text-slate-700 md:text-lg">{t("landingHeadline")}</p>
        <p className="mt-2 max-w-3xl text-sm text-slate-600">{t("landingBody")}</p>
        <div className="mt-7 flex flex-wrap gap-3">
          <Link
            href="/register"
            className="rounded-xl bg-emerald-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-emerald-700"
          >
            {t("landingPrimary")}
          </Link>
          <Link
            href="/dashboard"
            className="rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
          >
            {t("landingSecondary")}
          </Link>
        </div>
      </div>

      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">{t("landingSafetyNote")}</div>
    </section>
  );
}
