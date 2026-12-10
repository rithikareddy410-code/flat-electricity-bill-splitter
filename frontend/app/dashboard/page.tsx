

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type MyBill = {
  bill_id: string;
  billing_period_start: string;
  billing_period_end: string;
  due_date: string;
  units_consumed: number;
  total_amount: number;
  my_share: {
    member_id: string;
    days_stayed: number;
    amount: number;
    is_paid: boolean;
  };
  bill_status: string;
};

type User = {
  name?: string;
  email?: string;
};

export default function MemberDashboard() {
  const router = useRouter();

  const [token, setToken] = useState("");
  const [user, setUser] = useState<User | null>(null);
  const [bills, setBills] = useState<MyBill[]>([]);
  const [selectedBillId, setSelectedBillId] = useState("");
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const savedToken = sessionStorage.getItem("access_token");
    const savedUser = sessionStorage.getItem("user");

    if (!savedToken || !savedUser) {
      router.push("/");
      return;
    }

    setToken(savedToken);

    try {
      setUser(JSON.parse(savedUser));
    } catch {
      setError("Could not read account details.");
    }

    async function loadBills() {
      try {
        const response = await fetch(`${API_URL}/bills/my-bills`, {
          headers: {
            Authorization: `Bearer ${savedToken}`,
          },
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.detail || "Could not load bills.");
        }

        const billList: MyBill[] = data.bills || [];

        setBills(billList);

        if (billList.length > 0) {
          setSelectedBillId(billList[0].bill_id);
        }
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Something went wrong."
        );
      } finally {
        setLoading(false);
      }
    }

    loadBills();
  }, [router]);

  const selectedBill = bills.find(
    (bill) => bill.bill_id === selectedBillId
  );

  async function updatePayment() {
    if (!selectedBill || !token) return;

    setUpdating(true);
    setMessage("");
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/bills/${selectedBill.bill_id}/payment`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            is_paid: !selectedBill.my_share.is_paid,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Payment update failed.");
      }

      setBills((previousBills) =>
        previousBills.map((bill) =>
          bill.bill_id === selectedBill.bill_id
            ? {
                ...bill,
                my_share: {
                  ...bill.my_share,
                  is_paid: data.is_paid,
                },
                bill_status: data.bill_status,
              }
            : bill
        )
      );

      setMessage("Payment status updated successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setUpdating(false);
    }
  }

  function logout() {
    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("user");
    router.push("/");
  }

  if (loading) {
    return <main style={{ padding: 30 }}>Loading your bills...</main>;
  }

  return (
    <main
      style={{
        maxWidth: 1000,
        margin: "30px auto",
        padding: 20,
        fontFamily: "Arial, sans-serif",
      }}
    >
      <header
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 12,
        }}
      >
        <div>
          <h1>Member Dashboard</h1>
          <p>Welcome, {user?.name || "Member"}!</p>
        </div>

        <button onClick={logout} style={buttonStyle}>
          Logout
        </button>
      </header>

      <hr />

      <h2>My Electricity Bills</h2>
      <p>All electricity bills assigned to your account.</p>

      {error && (
        <p style={{ color: "red" }}>{error}</p>
      )}

      {message && (
        <p style={{ color: "green" }}>{message}</p>
      )}

      {bills.length === 0 ? (
        <p>No electricity bills found for your account.</p>
      ) : (
        <>
          <p>
            <strong>Total bills:</strong> {bills.length}
          </p>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
              gap: 12,
              marginBottom: 25,
            }}
          >
            {bills.map((bill, index) => (
              <button
                key={bill.bill_id}
                onClick={() => {
                  setSelectedBillId(bill.bill_id);
                  setMessage("");
                  setError("");
                }}
                style={{
                  ...buttonStyle,
                  textAlign: "left",
                  border:
                    selectedBillId === bill.bill_id
                      ? "2px solid #2563eb"
                      : "1px solid #ccc",
                  background:
                    selectedBillId === bill.bill_id
                      ? "#eff6ff"
                      : "white",
                  color: "#111",
                }}
              >
                <strong>Bill {index + 1}</strong>
                <p>
                  Period: {bill.billing_period_start} to{" "}
                  {bill.billing_period_end}
                </p>
                <p>Your share: ₹{bill.my_share.amount}</p>
                <p>
                  Payment: {bill.my_share.is_paid ? "Paid" : "Unpaid"}
                </p>
              </button>
            ))}
          </div>

          {selectedBill && (
            <section
              style={{
                border: "1px solid #ddd",
                borderRadius: 10,
                padding: 20,
              }}
            >
              <h2>Selected Bill Details</h2>

              <p>
                <strong>Bill ID:</strong> {selectedBill.bill_id}
              </p>
              <p>
                <strong>Billing Period:</strong>{" "}
                {selectedBill.billing_period_start} to{" "}
                {selectedBill.billing_period_end}
              </p>
              <p>
                <strong>Due Date:</strong> {selectedBill.due_date}
              </p>
              <p>
                <strong>Units Consumed:</strong>{" "}
                {selectedBill.units_consumed}
              </p>
              <p>
                <strong>Total Electricity Bill:</strong> ₹
                {selectedBill.total_amount}
              </p>

              <hr />

              <h3>My Share</h3>
              <p>
                <strong>Days Stayed:</strong>{" "}
                {selectedBill.my_share.days_stayed}
              </p>
              <p>
                <strong>My Electricity Share:</strong> ₹
                {selectedBill.my_share.amount}
              </p>
              <p>
                <strong>Payment Status:</strong>{" "}
                {selectedBill.my_share.is_paid ? "Paid" : "Unpaid"}
              </p>
              <p>
                <strong>Bill Status:</strong>{" "}
                {selectedBill.bill_status}
              </p>

              <button
                onClick={updatePayment}
                disabled={updating}
                style={{
                  ...buttonStyle,
                  background: "#2563eb",
                  color: "white",
                  marginTop: 12,
                  opacity: updating ? 0.6 : 1,
                }}
              >
                {updating
                  ? "Updating..."
                  : selectedBill.my_share.is_paid
                    ? "Mark as Unpaid"
                    : "Mark as Paid"}
              </button>

              <p style={{ color: "#666", fontSize: 13 }}>
                This button updates the payment status for testing.
                It does not transfer money.
              </p>
            </section>
          )}
        </>
      )}

      <hr style={{ marginTop: 30 }} />

      <h3>Account Details</h3>
      <p>Name: {user?.name || "Member"}</p>
      <p>Email: {user?.email || "Not available"}</p>
    </main>
  );
}

const buttonStyle: React.CSSProperties = {
  padding: "12px 16px",
  borderRadius: 6,
  border: "1px solid #ccc",
  cursor: "pointer",
  background: "white",
};
