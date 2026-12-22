const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080";

export type PlanId = "starter" | "pro" | "shop";

export async function createOrder(plan: PlanId, email?: string) {
  const res = await fetch(`${API_URL}/api/create-order`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ plan, email }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<{
    order_id: string;
    amount: number;
    currency: string;
    key_id: string;
    mock: boolean;
  }>;
}

export async function verifyPayment(payload: {
  plan: PlanId;
  email: string;
  razorpay_order_id: string;
  razorpay_payment_id: string;
  razorpay_signature: string;
}) {
  const res = await fetch(`${API_URL}/api/verify-payment`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
