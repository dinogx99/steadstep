import Link from "next/link";

export default function NotFound() {
  return (
    <section className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-6">
      <h1 className="text-2xl font-bold text-slate-900">404</h1>
      <p className="text-sm text-slate-600">Page not found.</p>
      <Link
        href="/"
        className="w-fit rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700"
      >
        Go home
      </Link>
    </section>
  );
}
