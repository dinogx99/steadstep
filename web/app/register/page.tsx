"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";

import { ApiError, fetchCurrentUser, registerUser } from "../../lib/api";
import { hasSessionTokens, setStoredTokens } from "../../lib/auth";
import { useLocale } from "../../components/AppProviders";

export default function RegisterPage() {
  const router = useRouter();
  const { t, setLocale } = useLocale();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (hasSessionTokens()) {
      router.replace("/dashboard");
    }
  }, [router]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      const auth = await registerUser({
        email: email.trim(),
        password,
        full_name: fullName.trim() ? fullName.trim() : null,
      });
      setStoredTokens(auth.tokens);

      const me = await fetchCurrentUser();
      setLocale(me.settings.locale);
      router.push("/dashboard");
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message || t("authErrorDefault"));
      } else {
        setError(t("authErrorDefault"));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="mx-auto w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h1 className="text-2xl font-bold text-slate-900">{t("registerTitle")}</h1>
      <p className="mt-2 text-sm text-slate-600">{t("registerSubtitle")}</p>

      <form className="mt-6 grid gap-4" onSubmit={handleSubmit}>
        <label className="grid gap-1 text-sm text-slate-700">
          <span>{t("fullNameLabel")}</span>
          <input
            className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 transition focus:ring-2"
            type="text"
            autoComplete="name"
            value={fullName}
            onChange={(event) => setFullName(event.target.value)}
          />
        </label>

        <label className="grid gap-1 text-sm text-slate-700">
          <span>{t("emailLabel")}</span>
          <input
            className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 transition focus:ring-2"
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </label>

        <label className="grid gap-1 text-sm text-slate-700">
          <span>{t("passwordLabel")}</span>
          <input
            className="rounded-lg border border-slate-300 px-3 py-2 outline-none ring-emerald-200 transition focus:ring-2"
            type="password"
            autoComplete="new-password"
            required
            minLength={8}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>

        {error ? <p className="rounded-lg border border-rose-200 bg-rose-50 p-2 text-sm text-rose-700">{error}</p> : null}

        <button
          className="rounded-lg bg-emerald-600 px-4 py-2 font-semibold text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-70"
          type="submit"
          disabled={submitting}
        >
          {submitting ? t("loading") : t("submitRegister")}
        </button>
      </form>

      <p className="mt-4 text-sm text-slate-600">
        {t("haveAccount")}{" "}
        <Link href="/login" className="font-semibold text-emerald-700 underline-offset-4 hover:underline">
          {t("goLogin")}
        </Link>
      </p>
    </section>
  );
}
