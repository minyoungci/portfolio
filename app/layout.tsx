import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import Navigation from "@/components/Navigation";
import RevealObserver from "@/components/RevealObserver";
import { getHomeSections } from "@/lib/sections";
import { siteUrl } from "@/lib/site";
import { OPENING_BOOT_SCRIPT } from "@/lib/opening";
import { profile } from "@/data/profile";
import "pretendard/dist/web/variable/pretendardvariable-dynamic-subset.css";
import "./globals.css";

// All fonts are self-hosted from npm packages (no request to Google at build or run time).
// Fraunces: the display serif (names, section titles). Inter: Latin UI text. Pretendard: Hangul,
// loaded as unicode-range slices so a page only downloads the glyphs it uses. JetBrains Mono: meta.
const fraunces = localFont({
  src: [
    { path: "../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-opsz-normal.woff2", style: "normal" },
    { path: "../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-opsz-italic.woff2", style: "italic" },
  ],
  weight: "100 900",
  variable: "--font-fraunces",
  display: "swap",
});

const inter = localFont({
  src: "../node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  weight: "100 900",
  variable: "--font-inter",
  display: "swap",
});

const mono = localFont({
  src: "../node_modules/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2",
  weight: "100 800",
  variable: "--font-jetbrains",
  display: "swap",
});

const description = profile.identityEn || profile.identity;

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: `${profile.name} — ${profile.tagline}`,
    template: `%s — ${profile.name}`,
  },
  description,
  openGraph: {
    title: `${profile.name} — ${profile.tagline}`,
    description,
    siteName: profile.name,
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#0e0d0c",
  colorScheme: "dark",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko" className={`${fraunces.variable} ${inter.variable} ${mono.variable}`} suppressHydrationWarning>
      <head>
        {/* Decides before first paint whether the room opening plays, so neither the page nor
            the overlay flashes. Sets <html data-opening="on"> only on a first visit to "/". */}
        <script dangerouslySetInnerHTML={{ __html: OPENING_BOOT_SCRIPT }} />
      </head>
      <body className="bg-background text-foreground font-sans antialiased">
        <a className="skip-link" href="#main-content">본문으로 건너뛰기</a>
        <Navigation sections={getHomeSections()} />
        <RevealObserver />
        {children}
      </body>
    </html>
  );
}
