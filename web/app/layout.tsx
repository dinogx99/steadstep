import type { Metadata } from "next";

import { AppProviders } from "../components/AppProviders";
import { Header } from "../components/Header";

import "./globals.css";

export const metadata: Metadata = {
  title: "Steadstep",
  description: "Daily goals, habits and bilingual check-ins."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" dir="ltr">
      <body>
        <AppProviders>
          <Header />
          <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-6">{children}</main>
        </AppProviders>
      </body>
    </html>
  );
}
