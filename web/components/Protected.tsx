"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { fetchCurrentUser } from "../lib/api";
import { clearStoredTokens, hasSessionTokens } from "../lib/auth";
import { useLocale } from "./AppProviders";

export function Protected({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { t } = useLocale();
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let active = true;

    const verify = async () => {
      if (!hasSessionTokens()) {
        router.replace("/login");
        return;
      }

      try {
        await fetchCurrentUser();
        if (active) {
          setReady(true);
        }
      } catch {
        clearStoredTokens();
        if (active) {
          router.replace("/login");
        }
      }
    };

    void verify();

    return () => {
      active = false;
    };
  }, [router]);

  if (!ready) {
    return <div className="rounded-xl bg-white p-6 text-sm text-slate-600">{t("loadingSession")}</div>;
  }

  return <>{children}</>;
}
