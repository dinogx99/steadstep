"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { AUTH_CHANGED_EVENT, clearStoredTokens, hasSessionTokens } from "../lib/auth";
import type { TranslationKey } from "../lib/i18n";
import { useLocale } from "./AppProviders";

interface NavItem {
  href: string;
  label: TranslationKey;
  protected: boolean;
}

export function Header() {
  const pathname = usePathname();
  const router = useRouter();
  const { t, toggleLocale } = useLocale();
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const updateAuthState = () => {
      setIsAuthenticated(hasSessionTokens());
    };
    updateAuthState();

    window.addEventListener(AUTH_CHANGED_EVENT, updateAuthState);
    window.addEventListener("storage", updateAuthState);
    return () => {
      window.removeEventListener(AUTH_CHANGED_EVENT, updateAuthState);
      window.removeEventListener("storage", updateAuthState);
    };
  }, []);

  const navItems = useMemo<NavItem[]>(
    () => [
      { href: "/", label: "navHome", protected: false },
      { href: "/dashboard", label: "navDashboard", protected: true },
      { href: "/ai", label: "navAI", protected: true },
      { href: "/settings", label: "navSettings", protected: true },
    ],
    [],
  );

  const visibleItems = navItems.filter((item) => !item.protected || isAuthenticated);

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3 md:px-6">
        <Link href="/" className="text-lg font-bold tracking-wide text-slate-900">
          {t("appName")}
        </Link>

        <nav className="flex items-center gap-2">
          {visibleItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
                  isActive ? "bg-emerald-600 text-white" : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                {t(item.label)}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={toggleLocale}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
          >
            {t("switchLocale")}
          </button>

          {isAuthenticated ? (
            <button
              type="button"
              onClick={() => {
                clearStoredTokens();
                router.push("/login");
              }}
              className="rounded-lg bg-slate-900 px-3 py-2 text-sm font-semibold text-white transition hover:bg-slate-800"
            >
              {t("navLogout")}
            </button>
          ) : (
            <>
              <Link
                href="/login"
                className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
              >
                {t("navLogin")}
              </Link>
              <Link
                href="/register"
                className="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700"
              >
                {t("navRegister")}
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
