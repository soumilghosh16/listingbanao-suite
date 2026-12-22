"use client";

import { useState } from "react";
import { createOrder, verifyPayment, type PlanId } from "@/lib/api";

declare global {
  interface Window {
    Razorpay?: new (options: Record<string, unknown>) => { open: () => void };
  }
}

const PLANS: {
  id: PlanId;
  name: string;
  price: string;
  popular?: boolean;
  features: string[];
}[] = [
  {
    id: "starter",
    name: "Starter",
    price: "₹9,999",
    features: ["1 PC", "500 listings / month", "Amazon + Meesho CSV", "Hindi + English"],
  },
  {
    id: "pro",
    name: "Pro",
    price: "₹19,999",
    popular: true,
    features: ["1 PC", "Unlimited listings", "All templates", "Priority email support"],
  },
  {
    id: "shop",
    name: "Shop",
    price: "₹14,999",
    features: ["1 PC", "Unlimited listings", "WhatsApp product messages", "Catalog export"],
  },
];

function loadRazorpay(): Promise<boolean> {
  return new Promise((resolve) => {
    if (window.Razorpay) {
      resolve(true);
      return;
    }
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => resolve(true);
    script.onerror = () => resolve(false);
    document.body.appendChild(script);
  });
}

export function PricingSection() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState<PlanId | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function checkout(plan: PlanId) {
    setError(null);
    if (!email.includes("@")) {
      setError("Valid email chahiye — license yahi bhejenge.");
      return;
    }
    setLoading(plan);
    try {
      const order = await createOrder(plan, email);

      if (order.mock) {
        await verifyPayment({
          plan,
          email,
          razorpay_order_id: order.order_id,
          razorpay_payment_id: `pay_mock_${Date.now()}`,
          razorpay_signature: "mock",
        });
        window.location.href = `/thanks?plan=${plan}`;
        return;
      }

      const ok = await loadRazorpay();
      if (!ok || !window.Razorpay) {
        throw new Error("Razorpay script load nahi hui");
      }

      const keyId = process.env.NEXT_PUBLIC_RAZORPAY_KEY_ID || order.key_id;
      const rzp = new window.Razorpay({
        key: keyId,
        amount: order.amount,
        currency: order.currency,
        name: "ListingBanao",
        description: `${plan} — one-time license`,
        order_id: order.order_id,
        prefill: { email },
        handler: async (response: {
          razorpay_payment_id: string;
          razorpay_order_id: string;
          razorpay_signature: string;
        }) => {
          await verifyPayment({
            plan,
            email,
            razorpay_order_id: response.razorpay_order_id,
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_signature: response.razorpay_signature,
          });
          window.location.href = `/thanks?plan=${plan}`;
        },
        theme: { color: "#f59e0b" },
      });
      rzp.open();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Checkout failed");
    } finally {
      setLoading(null);
    }
  }

  return (
    <section id="pricing">
      <div className="checkout-form">
        <label htmlFor="email">Email (license + download link)</label>
        <input
          id="email"
          type="email"
          placeholder="you@example.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      </div>
      {error && <p style={{ color: "#f87171" }}>{error}</p>}
      <div className="pricing-grid">
        {PLANS.map((p) => (
          <div key={p.id} className={`card${p.popular ? " popular" : ""}`}>
            {p.popular && <span className="badge">Sabse popular</span>}
            <h3>{p.name}</h3>
            <p className="price">
              {p.price} <span>ek baar</span>
            </p>
            <ul>
              {p.features.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
            <button
              type="button"
              className="btn"
              disabled={loading !== null}
              onClick={() => checkout(p.id)}
            >
              {loading === p.id ? "Processing…" : "Buy & download"}
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}
