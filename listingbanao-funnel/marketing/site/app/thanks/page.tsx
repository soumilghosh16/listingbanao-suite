import Link from "next/link";

export default function ThanksPage({
  searchParams,
}: {
  searchParams: { plan?: string };
}) {
  return (
    <main className="container hero">
      <h1>Payment successful</h1>
      <p>
        Apne email mein <strong>license key</strong> aur <strong>download link</strong> check karo (spam
        folder bhi dekho).
      </p>
      {searchParams.plan && (
        <p>
          Plan: <strong>{searchParams.plan}</strong>
        </p>
      )}
      <p style={{ color: "var(--muted)" }}>
        API <code>MOCK_PAYMENTS=true</code> par email console mein log hoti hai — developer terminal
        dekho.
      </p>
      <Link href="/" className="btn btn-secondary" style={{ maxWidth: 240, margin: "2rem auto 0" }}>
        Home
      </Link>
    </main>
  );
}
