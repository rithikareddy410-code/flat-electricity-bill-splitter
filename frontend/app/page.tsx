
"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export default function Home() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed.");
      }

      if (!data.access_token || !data.user) {
        throw new Error("Invalid server response.");
      }

      sessionStorage.setItem("access_token", data.access_token);
sessionStorage.setItem("user", JSON.stringify(data.user));

if (data.user.role === "flat_admin") {
  router.push("/admin");
} else {
  router.push("/dashboard");
}
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect to the backend."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="grid min-h-screen bg-slate-50 lg:grid-cols-2">

      <section className="hidden flex-col justify-between bg-[#111C35] p-16 text-white lg:flex">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-400 text-2xl text-slate-900">
            ⚡
          </div>
          <div>
            <h1 className="text-xl font-bold">FlatSplit</h1>
            <p className="text-xs text-slate-400">
              SMART ELECTRICITY MANAGEMENT
            </p>
          </div>
        </div>

        <div className="max-w-lg">
          <p className="mb-4 font-semibold uppercase tracking-widest text-emerald-400">
            Simple. Fair. Transparent.
          </p>
          <h2 className="text-5xl font-bold leading-tight">
            Electricity bills,
            <span className="block text-emerald-400">
              made simple.
            </span>
          </h2>
          <p className="mt-6 text-lg leading-8 text-slate-300">
            Manage shared electricity expenses, split bills fairly,
            track payments and stay updated with automatic reminders.
          </p>

          <div className="mt-12 space-y-7">
            {[
              ["01", "Smart Bill Splitting", "Fair expense distribution among flat members."],
              ["02", "Payment Tracking", "Know who has paid and what remains."],
              ["03", "Automatic Reminders", "Stay updated on upcoming bill payments."],
            ].map(([number, title, description]) => (
              <div key={number} className="flex gap-5">
                <span className="font-bold text-emerald-400">{number}</span>
                <div>
                  <h3 className="font-semibold">{title}</h3>
                  <p className="mt-1 text-sm text-slate-400">{description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-slate-500">
          © 2026 FlatSplit. All rights reserved.
        </p>
      </section>

      <section className="flex min-h-screen items-center justify-center px-6 py-12">
        <div className="w-full max-w-md">

          <div className="mb-10 flex items-center gap-3 lg:hidden">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#111C35] text-2xl text-emerald-400">
              ⚡
            </div>
            <h1 className="text-xl font-bold text-slate-900">FlatSplit</h1>
          </div>

          <p className="mb-3 text-sm font-bold tracking-widest text-emerald-600">
            WELCOME BACK
          </p>

          <h2 className="text-4xl font-bold text-slate-900">
            Sign in to your account
          </h2>

          <p className="mt-3 mb-9 text-sm leading-6 text-slate-500">
            Enter your credentials to access your electricity management dashboard.
          </p>

          <form onSubmit={handleLogin} className="space-y-6">

            <div>
              <label htmlFor="email" className="mb-2 block text-sm font-semibold text-slate-700">
                Email address
              </label>
              <input
                id="email"
                type="email"
                required
                autoComplete="email"
                placeholder="Enter your email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-4 py-4 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10"
              />
            </div>

            <div>
              <label htmlFor="password" className="mb-2 block text-sm font-semibold text-slate-700">
                Password
              </label>

              <div className="relative">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  required
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-4 py-4 pr-20 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-xs font-semibold text-slate-500"
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>

            {error && (
              <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                {error}
              </p>
            )}

            {message && (
              <p role="status" className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-700">
                {message}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-[#111C35] px-5 py-4 text-sm font-bold text-white transition hover:bg-emerald-600 disabled:opacity-60"
            >
              {loading ? "Signing in..." : "Sign in to FlatSplit →"}
            </button>
          </form>

          <div className="mt-10 border-t border-slate-200 pt-6 text-center text-xs leading-6 text-slate-400">
            Secure electricity expense management for flat residents.
          </div>
        </div>
      </section>
    </main>
  );
}
