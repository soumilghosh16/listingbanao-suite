import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ListingBanao — Amazon / Meesho listing software",
  description:
    "Product photo se Hindi + English listing. Ek baar payment, monthly fee nahi. Apne computer par chalega.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="hi">
      <body>{children}</body>
    </html>
  );
}
