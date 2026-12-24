import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import "@fontsource/inter/latin-400.css";
import "@fontsource/inter/latin-500.css";
import "@fontsource/inter/latin-600.css";
import "@fontsource/inter/latin-700.css";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "@fontsource/ibm-plex-mono/latin-500.css";
import "./globals.css";
import { Duidingsbron } from "./duiding";
import { leesDuiding } from "./duidingsbestanden";
import { Toegang } from "./toegang";

// Rollen en sjabloon worden bij de build gelezen en gekeurd; een fout daarin houdt de build tegen.
export const dynamic = "force-static";
export const metadata: Metadata = { title: "AIMM" };

export default function Kader({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="nl">
      <body>
        <header className="site-header">
          <div className="container">
            <Link href="/" className="brand-mark">
              <svg className="logo" viewBox="0 0 32 32" width={32} height={32} aria-hidden="true">
                <path className="logo-mark" d="M16 2L4 28h6l6-14 6 14h6L16 2zm0 8l4 10h-8l4-10z" />
                <path className="logo-accent" d="M14 18l-3 3 5 5 10-12-3-2-7 8-2-2z" />
              </svg>
              <strong>AIMM</strong>
            </Link>
            <div id="kop-actie" className="kop-actie"/>
          </div>
        </header>
        <main className="container"><Toegang><Duidingsbron value={leesDuiding()}>{children}</Duidingsbron></Toegang></main>
      </body>
    </html>
  );
}
