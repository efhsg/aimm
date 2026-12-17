"use client";

import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { verzoek, update, type Bevestiging } from "./versie";
import { Melding } from "./melding";

const VERLOPEN = "aimm-sessie-verlopen";

/** `fetch` voor beveiligde gegevens: bij een 401 toont `Toegang` het ontgrendelscherm. */
export async function haal(url: string, init?: RequestInit, actie?: Bevestiging) {
  const antwoord = await verzoek(url, init, actie);
  if (antwoord.status === 401) window.dispatchEvent(new Event(VERLOPEN));
  return antwoord;
}

type Stand = "laden" | "lokaal" | "open" | "slot" | "bezig" | "fout" | "slotfout";

export function Toegang({ children }: { children: ReactNode }) {
  const [stand, zetStand] = useState<Stand>("laden");
  const [verlopen, zetVerlopen] = useState(false);
  const [fout, zetFout] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    verzoek("/api/v1/auth/session", { signal: controller.signal, cache: "no-store" })
      .then(async (antwoord) => {
        if (antwoord.status === 401) return zetStand("slot");
        if (!antwoord.ok) throw new Error();
        zetStand((await antwoord.json()).local ? "lokaal" : "open");
      })
      .catch(() => { if (!controller.signal.aborted) zetStand("fout"); });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    function naVerlopen() {
      zetVerlopen(true);
      zetFout("");
      zetStand("slot");
    }
    window.addEventListener(VERLOPEN, naVerlopen);
    return () => window.removeEventListener(VERLOPEN, naVerlopen);
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const key = new FormData(form).get("key");
    form.reset();
    zetStand("bezig");
    zetVerlopen(false);
    zetFout("");
    let reden = "Server niet bereikbaar.";
    try {
      const antwoord = await verzoek("/api/v1/auth/unlock", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key }),
      }, "ontgrendelen");
      if (antwoord.ok) return zetStand("open");
      reden = `De server gaf een fout (${antwoord.status}).`;
      if (antwoord.status === 401) reden = "Onjuiste sleutel.";
      // De server kent het toegestane adres en noemt het in de weigering.
      if (antwoord.status === 403) reden = `${(await antwoord.json()).detail} Je sleutel is niet gecontroleerd.`;
    } catch {
      // `reden` beschrijft de fout al.
    }
    zetFout(reden);
    zetStand("slot");
  }

  async function vergrendel() {
    zetStand("laden");
    try {
      const antwoord = await verzoek("/api/v1/auth/lock", { method: "POST" }, "vergrendelen");
      zetStand(antwoord.ok || antwoord.status === 401 ? "slot" : "slotfout");
    } catch {
      zetStand("slotfout");
    }
  }

  if (stand === "laden") return <p role="status" className="muted">Toegang controleren…</p>;
  if (stand === "fout") return (
    <Melding soort="fout" kop="Toegang controleren mislukt."
      knop={<button onClick={() => window.location.reload()}>Opnieuw proberen</button>}/>
  );
  if (stand === "slotfout") return (
    <Melding soort="fout" kop="Vergrendelen mislukt."
      knop={<button onClick={vergrendel}>Opnieuw proberen</button>}>AIMM kan nog open zijn.</Melding>
  );
  if (stand === "lokaal") return children;
  if (stand === "open") return (
    <>
      {createPortal(<button onClick={vergrendel}>Vergrendelen</button>, document.getElementById("kop-actie")!)}
      {update?.actie === "vergrendelen" && <Melding soort="info" kop="AIMM is bijgewerkt.">
        AIMM is nog open. Kies opnieuw Vergrendelen.
      </Melding>}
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
        {update?.actie === "ontgrendelen" && <Melding soort="info" kop="AIMM is bijgewerkt.">
          Voer je sleutel opnieuw in om AIMM te ontgrendelen.
        </Melding>}
        {stand === "bezig" && <p role="status" className="muted">Ontgrendelen…</p>}
        {verlopen && <Melding soort="info" kop="Je sessie is verlopen.">Ontgrendel AIMM opnieuw.</Melding>}
        {fout && <Melding soort="fout" kop="Ontgrendelen mislukt.">{fout}</Melding>}
        <form method="post" onSubmit={submit} className="unlock-form">
          <label htmlFor="api-key" className="field-label">API-sleutel</label>
          <input id="api-key" name="key" type="password" autoComplete="off" disabled={stand === "bezig"} required />
          <button type="submit" className="btn-primary" disabled={stand === "bezig"}>
            Ontgrendelen
          </button>
        </form>
      </div>
    </section>
  );
}
