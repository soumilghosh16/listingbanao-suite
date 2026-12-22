import Link from "next/link";
import { PricingSection } from "@/components/PricingSection";

export default function HomePage() {
  return (
    <>
      <header className="container hero">
        <span className="badge">Monthly subscription nahi · Data aapke PC par</span>
        <h1>Product photo se Amazon / Meesho listing — Hindi + English</h1>
        <p>
          ListingBanao: photos upload karo, CSV download karo, Seller Central par import karo. Ek baar
          payment, lifetime license.
        </p>
        <Link href="#pricing" className="btn" style={{ maxWidth: 280, margin: "0 auto" }}>
          Pricing dekho
        </Link>
      </header>

      <main className="container">
        <PricingSection />

        <section className="faq">
          <h2>FAQ</h2>
          <div className="faq-item">
            <strong>Gemini API key chahiye?</strong>
            <p>
              Haan — listing banane ke liye aap apna Google Gemini API key app mein daalenge (cost Google
              se direct).
            </p>
          </div>
          <div className="faq-item">
            <strong>Kitne computers par chalega?</strong>
            <p>Har license ek PC par activate hoti hai. Doosra PC? naya license ya support se transfer.</p>
          </div>
          <div className="faq-item">
            <strong>Refund?</strong>
            <p>7 din, agar license activate nahi hui ya 10 se kam listings process hui hon.</p>
          </div>
        </section>
      </main>

      <footer className="container">
        <p>
          <Link href="/thanks">Payment help</Link> · Product app:{" "}
          <code>../listingbanao</code>
        </p>
      </footer>
    </>
  );
}
