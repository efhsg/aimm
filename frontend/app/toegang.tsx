"use client";

import { useEffect, useState, type FormEvent, type ReactNode } from "react";

const VERLOPEN = "aimm-sessie-verlopen";

/** `fetch` voor beveiligde gegevens: bij een 401 toont `Toegang` het ontgrendelscherm. */
export async function haal(url: string, init?: RequestInit) {
  const antwoord = await fetch(url, init);
  if (antwoord.status === 401) window.dispatchEvent(new Event(VERLOPEN));
  return antwoord;
}

type Stand = "laden" | "lokaal" | "open" | "slot" | "bezig" | "fout";

export function Toegang({ children }: { children: ReactNode }) {
  const [stand, zetStand] = useState<Stand>("laden");
  const [melding, meld] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/v1/auth/session", { signal: controller.signal, cache: "no-store" })
      .then(async (antwoord) => {
        if (antwoord.status === 401) return zetStand("slot");
        if (!antwoord.ok) throw new Error();
        zetStand((await antwoord.json()).local ? "lokaal" : "open");
      })
      .catch(() => { if (!controller.signal.aborted) zetStand("fout"); });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    function verlopen() {
      meld("Je sessie is verlopen. Ontgrendel AIMM opnieuw.");
      zetStand("slot");
    }
    window.addEventListener(VERLOPEN, verlopen);
    return () => window.removeEventListener(VERLOPEN, verlopen);
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const key = new FormData(form).get("key");
    form.reset();
    zetStand("bezig");
    meld("");
    try {
      const antwoord = await fetch("/api/v1/auth/unlock", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key }),
      });
      if (antwoord.ok) return zetStand("open");
      if (antwoord.status === 401) meld("Ontgrendelen mislukt: Onjuiste sleutel.");
      else if (antwoord.status === 403) meld(
        `Ontgrendelen mislukt: AIMM staat het adres ${window.location.origin} niet toe. Je sleutel is niet gecontroleerd. ` +
        "Open AIMM op het ingestelde adres, standaard http://127.0.0.1:8504.",
      );
      else meld(`Ontgrendelen mislukt: De server gaf een fout (${antwoord.status}).`);
    } catch {
      meld("Ontgrendelen mislukt: Server niet bereikbaar.");
    }
    zetStand("slot");
  }

  async function vergrendel() {
    zetStand("laden");
    try {
      const antwoord = await fetch("/api/v1/auth/lock", { method: "POST" });
      zetStand(antwoord.ok || antwoord.status === 401 ? "slot" : "fout");
    } catch {
      zetStand("fout");
    }
  }

  if (stand === "laden") return <p role="status">Toegang controleren…</p>;
  if (stand === "fout") return <p role="alert">Toegang niet bevestigd. Laad de pagina opnieuw.</p>;
  if (stand === "lokaal") return children;
  if (stand === "open") return (
    <>
      <button onClick={vergrendel}>Vergrendelen</button>
      {children}
    </>
  );

  return (
    <section aria-labelledby="unlock-heading" className="card unlock-card">
      <div className="card-b">
        <h2 id="unlock-heading">Ontgrendelen</h2>
        <p className="muted">
          De sleutel staat als <code>AIMM_API_KEY</code> in de <code>.env</code> van deze installatie.
        </p>
        {stand === "bezig" && <p role="status">Ontgrendelen…</p>}
        {melding && <p role="alert">{melding}</p>}
        <form method="post" onSubmit={submit} className="unlock-form">
          <label htmlFor="api-key" className="field-label">API-sleutel</label>
          <input id="api-key" name="key" type="password" autoComplete="off" required />
          <button type="submit" className="btn-primary" disabled={stand === "bezig"}>
            Ontgrendelen
          </button>
        </form>
      </div>
    </section>
  );
}
