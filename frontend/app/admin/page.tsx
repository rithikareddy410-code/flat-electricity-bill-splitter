

"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export default function AdminDashboard() {
  const router = useRouter();

  const [user, setUser] = useState<any>(null);
  const [token, setToken] = useState("");

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [createdBillId, setCreatedBillId] = useState("");

  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [units, setUnits] = useState("");
  const [amount, setAmount] = useState("");
  const [dueDate, setDueDate] = useState("");

  const [billId, setBillId] = useState("");

  // Multiple-member bill splitting
  const [selectedMembers, setSelectedMembers] = useState<string[]>([]);
  const [memberDays, setMemberDays] = useState<Record<string, string>>({});

  // Payment records
  const [payments, setPayments] = useState<any[]>([]);
  const [paymentsLoading, setPaymentsLoading] = useState(false);
  const [paymentsError, setPaymentsError] = useState("");

  // Activity logs
  const [activityLogs, setActivityLogs] = useState<any[]>([]);
  const [activityLoading, setActivityLoading] = useState(false);
  const [activityError, setActivityError] = useState("");
  const [activityTotal, setActivityTotal] = useState(0);
  const [activityFilter, setActivityFilter] = useState("ALL");

  // Member management
  const [members, setMembers] = useState<any[]>([]);
  const [membersLoading, setMembersLoading] = useState(false);
  const [membersError, setMembersError] = useState("");

  // Payment summary calculations
  const totalAmount = payments.reduce(
    (sum, payment) => sum + Number(payment.amount || 0),
    0
  );

  const paidAmount = payments
    .filter((payment) => payment.is_paid)
    .reduce(
      (sum, payment) => sum + Number(payment.amount || 0),
      0
    );

  const pendingAmount = totalAmount - paidAmount;

  const paidCount = payments.filter(
    (payment) => payment.is_paid
  ).length;

  const unpaidCount = payments.length - paidCount;

  // Authentication
  useEffect(() => {
    const savedToken = sessionStorage.getItem("access_token");
    const savedUser = sessionStorage.getItem("user");

    if (!savedToken || !savedUser) {
      router.replace("/");
      return;
    }

    try {
      const parsedUser = JSON.parse(savedUser);

      if (parsedUser.role !== "flat_admin") {
        router.replace("/dashboard");
        return;
      }

      setUser(parsedUser);
      setToken(savedToken);
      setLoading(false);
    } catch {
      sessionStorage.removeItem("access_token");
      sessionStorage.removeItem("user");
      router.replace("/");
    }
  }, [router]);

  // Common API request function
  async function apiRequest(
    path: string,
    method: string,
    body?: object
  ) {
    const response = await fetch(`${API_URL}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
        ...(body ? { "Content-Type": "application/json" } : {}),
      },
      ...(body ? { body: JSON.stringify(body) } : {}),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Request failed.");
    }

    return data;
  }

  // Create electricity bill
  async function createBill(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setBusy(true);

    try {
      const data = await apiRequest("/bills/", "POST", {
        billing_period_start: startDate,
        billing_period_end: endDate,
        units_consumed: Number(units),
        total_amount: Number(amount),
        due_date: dueDate,
      });

      setCreatedBillId(data.bill_id);
      setBillId(data.bill_id);

      setMessage(
        `Bill created successfully! Bill ID: ${data.bill_id}`
      );

      await loadActivityLogs();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not create bill."
      );
    } finally {
      setBusy(false);
    }
  }

  // Confirm electricity bill
  async function confirmBill(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setBusy(true);

    try {
      const data = await apiRequest(
        `/bills/${billId.trim()}/confirm`,
        "POST"
      );

      setMessage(data.message || "Bill confirmed successfully.");

      await loadActivityLogs();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Confirmation failed."
      );
    } finally {
      setBusy(false);
    }
  }

  // Load all payment records
  async function loadPayments() {
    setPaymentsLoading(true);
    setPaymentsError("");

    try {
      const data = await apiRequest(
        "/bills/admin/all-payments",
        "GET"
      );

      setPayments(data.payments || []);
    } catch (err) {
      setPaymentsError(
        err instanceof Error
          ? err.message
          : "Could not load payment records."
      );
    } finally {
      setPaymentsLoading(false);
    }
  }

  // Load all activity logs
  async function loadActivityLogs() {
    setActivityLoading(true);
    setActivityError("");

    try {
      const data = await apiRequest("/activity/admin/all", "GET");

      setActivityLogs(data.activity_logs || []);
      setActivityTotal(data.total_records || 0);
    } catch (err) {
      setActivityError(
        err instanceof Error
          ? err.message
          : "Could not load activity logs."
      );
    } finally {
      setActivityLoading(false);
    }
  }

  // Load all registered members
  async function loadMembers() {
    setMembersLoading(true);
    setMembersError("");

    try {
      const data = await apiRequest("/auth/members", "GET");
      setMembers(data.members || []);
    } catch (err) {
      setMembersError(
        err instanceof Error
          ? err.message
          : "Could not load members."
      );
    } finally {
      setMembersLoading(false);
    }
  }

  // Select or deselect a member
  function toggleMember(memberId: string) {
    setSelectedMembers((previous) =>
      previous.includes(memberId)
        ? previous.filter((id) => id !== memberId)
        : [...previous, memberId]
    );

    setMemberDays((previous) => ({
      ...previous,
      [memberId]: previous[memberId] || "30",
    }));
  }

  // Split electricity bill among selected members
  async function splitBill(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");

    if (selectedMembers.length === 0) {
      setError("Please select at least one member.");
      return;
    }

    const invalidMember = selectedMembers.find(
      (id) => !memberDays[id] || Number(memberDays[id]) < 1
    );

    if (invalidMember) {
      setError("Enter valid days stayed for every selected member.");
      return;
    }

    setBusy(true);

    try {
      const data = await apiRequest(
        `/bills/${billId.trim()}/split`,
        "POST",
        {
          members: selectedMembers.map((id) => ({
            member_id: id,
            days_stayed: Number(memberDays[id]),
          })),
        }
      );

      setMessage(
        `Bill split successfully! ${data.shares.length} member share(s) created.`
      );

      setSelectedMembers([]);
      setMemberDays({});

      await loadPayments();
      await loadActivityLogs();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Bill splitting failed."
      );
    } finally {
      setBusy(false);
    }
  }

  // Logout
  function logout() {
    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("user");
    router.replace("/");
  }

  // Filter activity logs
  const filteredActivityLogs =
    activityFilter === "ALL"
      ? activityLogs
      : activityLogs.filter(
          (log) => log.action === activityFilter
        );

  if (loading || !user) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-100">
        <p className="text-slate-600">
          Loading admin dashboard...
        </p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between bg-[#111C35] px-6 py-5 text-white md:px-10">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-400 text-2xl text-slate-900">
            ⚡
          </div>
          <div>
            <h1 className="text-xl font-bold">FlatSplit</h1>
            <p className="text-xs text-slate-400">
              Admin Dashboard
            </p>
          </div>
        </div>

        <button
          onClick={logout}
          className="rounded-lg border border-slate-500 px-4 py-2 text-sm hover:bg-white/10"
        >
          Logout
        </button>
      </header>

      <div className="mx-auto max-w-7xl px-6 py-10 md:px-10">
        <p className="text-sm font-semibold text-emerald-600">
          ADMIN CONTROL PANEL
        </p>

        <h2 className="mt-2 text-3xl font-bold text-slate-900">
          Welcome, {user.name}! 👋
        </h2>

        <p className="mt-2 text-slate-500">
          Manage electricity bills, confirm bills and distribute expenses.
        </p>

        {error && (
          <div
            role="alert"
            className="mt-6 rounded-xl bg-red-50 p-4 text-sm text-red-700"
          >
            {error}
          </div>
        )}

        {message && (
          <div
            role="status"
            className="mt-6 break-words rounded-xl bg-emerald-50 p-4 text-sm text-emerald-800"
          >
            {message}
          </div>
        )}

        <section className="mt-8 grid gap-6 lg:grid-cols-2">
          {/* Create bill */}
          <div className="rounded-2xl bg-white p-7 shadow-sm">
            <div className="mb-6 text-3xl">⚡</div>
            <h3 className="text-xl font-bold text-slate-900">
              Create Electricity Bill
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              Enter the electricity billing details.
            </p>

            <form onSubmit={createBill} className="mt-6 space-y-4">
              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Billing Period Start
                </label>
                <input
                  type="date"
                  required
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Billing Period End
                </label>
                <input
                  type="date"
                  required
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Units Consumed
                </label>
                <input
                  type="number"
                  min="0"
                  required
                  value={units}
                  onChange={(e) => setUnits(e.target.value)}
                  placeholder="Example: 100"
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Total Bill Amount (₹)
                </label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  required
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  placeholder="Example: 500"
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Due Date
                </label>
                <input
                  type="date"
                  required
                  value={dueDate}
                  onChange={(e) => setDueDate(e.target.value)}
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-xl bg-[#111C35] p-4 font-bold text-white hover:bg-emerald-600 disabled:opacity-60"
              >
                {busy ? "Processing..." : "Create Bill"}
              </button>
            </form>

            {createdBillId && (
              <p className="mt-4 break-all text-xs text-slate-500">
                Generated Bill ID: {createdBillId}
              </p>
            )}
          </div>

          {/* Confirm bill */}
          <div className="rounded-2xl bg-white p-7 shadow-sm">
            <div className="mb-6 text-3xl">✅</div>
            <h3 className="text-xl font-bold text-slate-900">
              Confirm Electricity Bill
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              Confirm a bill before splitting it among members.
            </p>

            <form onSubmit={confirmBill} className="mt-6 space-y-5">
              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Bill ID
                </label>
                <input
                  required
                  value={billId}
                  onChange={(e) => setBillId(e.target.value)}
                  placeholder="Enter the bill ID"
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-xl bg-emerald-600 p-4 font-bold text-white hover:bg-emerald-700 disabled:opacity-60"
              >
                Confirm Bill
              </button>
            </form>
          </div>

          {/* Multiple-member bill splitting */}
          <div className="rounded-2xl bg-white p-7 shadow-sm lg:col-span-2">
            <div className="mb-6 text-3xl">👥</div>

            <h3 className="text-xl font-bold text-slate-900">
              Split Bill Among Members
            </h3>

            <p className="mt-2 text-sm text-slate-500">
              Select members and enter how many days each person stayed.
            </p>

            <form onSubmit={splitBill} className="mt-6 space-y-5">
              <div>
                <label className="mb-2 block text-sm font-semibold text-slate-700">
                  Bill ID
                </label>
                <input
                  required
                  value={billId}
                  onChange={(e) => setBillId(e.target.value)}
                  placeholder="Enter confirmed Bill ID"
                  className="w-full rounded-lg border border-slate-200 p-3 text-slate-900"
                />
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="font-semibold text-slate-700">
                  Select Flat Members
                </p>

                <button
                  type="button"
                  onClick={loadMembers}
                  disabled={membersLoading}
                  className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-60"
                >
                  {membersLoading ? "Loading..." : "Load Members"}
                </button>
              </div>

              {membersError && (
                <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                  {membersError}
                </p>
              )}

              {members.length > 0 && (
                <div className="space-y-3">
                  {members.map((member) => {
                    const isSelected = selectedMembers.includes(member.id);

                    return (
                      <div
                        key={member.id}
                        className="grid gap-3 rounded-xl border border-slate-200 p-4 md:grid-cols-[1fr_180px]"
                      >
                        <label className="flex cursor-pointer items-center gap-3">
                          <input
                            type="checkbox"
                            checked={isSelected}
                            onChange={() => toggleMember(member.id)}
                            className="h-5 w-5 accent-emerald-600"
                          />

                          <span>
                            <span className="block font-semibold text-slate-900">
                              {member.name}
                            </span>
                            <span className="block text-sm text-slate-500">
                              {member.email}
                            </span>
                          </span>
                        </label>

                        <div>
                          <label className="mb-1 block text-xs font-semibold text-slate-600">
                            Days Stayed
                          </label>
                          <input
                            type="number"
                            min="1"
                            disabled={!isSelected}
                            value={memberDays[member.id] || "30"}
                            onChange={(e) =>
                              setMemberDays((previous) => ({
                                ...previous,
                                [member.id]: e.target.value,
                              }))
                            }
                            className="w-full rounded-lg border border-slate-200 p-2 text-slate-900 disabled:bg-slate-100 disabled:text-slate-400"
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              <p className="text-sm text-slate-600">
                Selected members: {selectedMembers.length}
              </p>

              <button
                type="submit"
                disabled={busy || membersLoading || selectedMembers.length === 0}
                className="w-full rounded-xl bg-[#111C35] p-4 font-bold text-white hover:bg-emerald-600 disabled:opacity-60"
              >
                {busy ? "Splitting Bill..." : "Split Electricity Bill"}
              </button>
            </form>
          </div>
        </section>

        {/* Member Management */}
        <section className="mt-8 rounded-2xl bg-white p-7 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-xl font-bold text-slate-900">
                Member Management
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                View all registered flat members and their details.
              </p>
            </div>

            <button
              type="button"
              onClick={loadMembers}
              disabled={membersLoading}
              className="rounded-xl bg-[#111C35] px-5 py-3 font-semibold text-white hover:bg-emerald-600 disabled:opacity-60"
            >
              {membersLoading ? "Loading..." : "View All Members"}
            </button>
          </div>

          {membersError && (
            <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
              {membersError}
            </p>
          )}

          {members.length > 0 && (
            <div className="mt-6 overflow-x-auto">
              <p className="mb-4 font-semibold text-slate-700">
                Total registered members: {members.length}
              </p>

              <table className="w-full min-w-[750px] text-left text-sm">
                <thead className="bg-slate-100 text-slate-700">
                  <tr>
                    <th className="p-3">Member Name</th>
                    <th className="p-3">Email</th>
                    <th className="p-3">Phone Number</th>
                    <th className="p-3">Member ID</th>
                  </tr>
                </thead>

                <tbody>
                  {members.map((member) => (
                    <tr
                      key={member.id}
                      className="border-b border-slate-100"
                    >
                      <td className="p-3 font-medium text-slate-900">
                        {member.name}
                      </td>
                      <td className="p-3 text-slate-600">
                        {member.email}
                      </td>
                      <td className="p-3 text-slate-600">
                        {member.phone_number || "Not provided"}
                      </td>
                      <td className="p-3 break-all text-xs text-slate-500">
                        {member.id}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!membersLoading &&
            !membersError &&
            members.length === 0 && (
              <p className="mt-6 text-sm text-slate-500">
                Click View All Members to display registered members.
              </p>
            )}
        </section>

        {/* Admin Payment Records */}
        <section className="mt-8 rounded-2xl bg-white p-7 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-xl font-bold text-slate-900">
                Admin Payment Records
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                View electricity bill payments from all members.
              </p>
            </div>

            <button
              type="button"
              onClick={loadPayments}
              disabled={paymentsLoading}
              className="rounded-xl bg-[#111C35] px-5 py-3 font-semibold text-white hover:bg-emerald-600 disabled:opacity-60"
            >
              {paymentsLoading ? "Loading..." : "Load Payment Records"}
            </button>
          </div>

          {paymentsError && (
            <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
              {paymentsError}
            </p>
          )}

          {payments.length > 0 && (
            <div className="mt-6 grid gap-4 md:grid-cols-3">
              <div className="rounded-xl bg-slate-50 p-5">
                <p className="text-sm text-slate-500">
                  Total Share Amount
                </p>
                <p className="mt-2 text-2xl font-bold text-slate-900">
                  ₹{totalAmount.toFixed(2)}
                </p>
              </div>

              <div className="rounded-xl bg-emerald-50 p-5">
                <p className="text-sm text-emerald-700">
                  Paid Amount
                </p>
                <p className="mt-2 text-2xl font-bold text-emerald-800">
                  ₹{paidAmount.toFixed(2)}
                </p>
                <p className="mt-1 text-xs text-emerald-700">
                  {paidCount} paid records
                </p>
              </div>

              <div className="rounded-xl bg-amber-50 p-5">
                <p className="text-sm text-amber-700">
                  Pending Amount
                </p>
                <p className="mt-2 text-2xl font-bold text-amber-800">
                  ₹{pendingAmount.toFixed(2)}
                </p>
                <p className="mt-1 text-xs text-amber-700">
                  {unpaidCount} unpaid records
                </p>
              </div>
            </div>
          )}

          {payments.length > 0 && (
            <div className="mt-6 overflow-x-auto">
              <p className="mb-4 font-semibold text-slate-700">
                Total payment records: {payments.length}
              </p>

              <table className="w-full min-w-[850px] text-left text-sm">
                <thead className="bg-slate-100 text-slate-700">
                  <tr>
                    <th className="p-3">Member</th>
                    <th className="p-3">Email</th>
                    <th className="p-3">Bill ID</th>
                    <th className="p-3">Days Stayed</th>
                    <th className="p-3">Share Amount</th>
                    <th className="p-3">Payment Status</th>
                  </tr>
                </thead>

                <tbody>
                  {payments.map((payment, index) => (
                    <tr
                      key={`${payment.bill_id}-${payment.member_id}-${index}`}
                      className="border-b border-slate-100"
                    >
                      <td className="p-3 font-medium text-slate-900">
                        {payment.member_name}
                      </td>
                      <td className="p-3 text-slate-600">
                        {payment.member_email}
                      </td>
                      <td className="p-3 text-slate-600">
                        {payment.bill_id}
                      </td>
                      <td className="p-3 text-slate-600">
                        {payment.days_stayed}
                      </td>
                      <td className="p-3 font-semibold text-slate-900">
                        ₹{Number(payment.amount || 0).toFixed(2)}
                      </td>
                      <td className="p-3">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${
                            payment.is_paid
                              ? "bg-emerald-100 text-emerald-700"
                              : "bg-red-100 text-red-700"
                          }`}
                        >
                          {payment.is_paid ? "Paid" : "Unpaid"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!paymentsLoading &&
            !paymentsError &&
            payments.length === 0 && (
              <p className="mt-6 text-sm text-slate-500">
                Click Load Payment Records to view payments.
              </p>
            )}
        </section>

        {/* Activity Logs */}
        <section className="mt-8 rounded-2xl bg-white p-7 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-xl font-bold text-slate-900">
                Activity Logs
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                Monitor important activities performed in FlatSplit.
              </p>
            </div>

            <button
              type="button"
              onClick={loadActivityLogs}
              disabled={activityLoading}
              className="rounded-xl bg-[#111C35] px-5 py-3 font-semibold text-white hover:bg-emerald-600 disabled:opacity-60"
            >
              {activityLoading ? "Loading..." : "Load Activity Logs"}
            </button>
          </div>

          {activityError && (
            <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
              {activityError}
            </p>
          )}

          {/* Activity Filter */}
          <div className="mt-5">
            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Filter Activities
            </label>

            <select
              value={activityFilter}
              onChange={(e) => setActivityFilter(e.target.value)}
              className="w-full rounded-lg border border-slate-200 p-3 text-slate-900 md:w-80"
            >
              <option value="ALL">All Activities</option>
              <option value="BILL_CREATED">Bill Created</option>
              <option value="BILL_CONFIRMED">Bill Confirmed</option>
              <option value="BILL_SPLIT">Bill Split</option>
              <option value="PAYMENT_STATUS_UPDATED">
                Payment Updated
              </option>
              <option value="USER_REGISTERED">User Registered</option>
            </select>
          </div>

          {filteredActivityLogs.length > 0 && (
            <div className="mt-6">
              <p className="mb-4 font-semibold text-slate-700">
                Total activity records: {activityTotal}
                {" "}({filteredActivityLogs.length} displayed)
              </p>

              <div className="overflow-x-auto">
                <table className="w-full min-w-[850px] text-left text-sm">
                  <thead className="bg-slate-100 text-slate-700">
                    <tr>
                      <th className="p-3">Action</th>
                      <th className="p-3">User ID</th>
                      <th className="p-3">Details</th>
                      <th className="p-3">Date and Time</th>
                    </tr>
                  </thead>

                  <tbody>
                    {filteredActivityLogs.map((log, index) => (
                      <tr
                        key={log._id || index}
                        className="border-b border-slate-100"
                      >
                        <td className="p-3 font-semibold text-slate-900">
                          {log.action || "Unknown action"}
                        </td>

                        <td className="p-3 break-all text-xs text-slate-600">
                          {log.user_id || "System"}
                        </td>

                        <td className="max-w-md p-3 text-slate-600">
                          <pre className="whitespace-pre-wrap break-words text-xs">
                            {JSON.stringify(log.details || {}, null, 2)}
                          </pre>
                        </td>

                        <td className="whitespace-nowrap p-3 text-slate-600">
                          {log.created_at
                            ? new Date(log.created_at).toLocaleString("en-IN")
                            : "Not available"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {!activityLoading &&
            !activityError &&
            filteredActivityLogs.length === 0 && (
              <p className="mt-6 text-sm text-slate-500">
                {activityLogs.length === 0
                  ? "Click Load Activity Logs to view recorded activities."
                  : "No activities found for the selected filter."}
              </p>
            )}
        </section>

        {/* Admin Account */}
        <section className="mt-8 rounded-2xl bg-white p-6 shadow-sm">
          <h3 className="font-bold text-slate-900">
            Admin Account
          </h3>
          <p className="mt-3 text-sm text-slate-600">
            Name: {user.name}
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Email: {user.email}
          </p>
          <p className="mt-2 text-sm capitalize text-emerald-600">
            Role: {user.role.replace("_", " ")}
          </p>
        </section>
      </div>

      <footer className="py-6 text-center text-xs text-slate-400">
        © 2026 FlatSplit. Electricity Management System.
      </footer>
    </main>
  );
}
