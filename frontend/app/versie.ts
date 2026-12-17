const versie = process.env.NEXT_PUBLIC_AIMM_BUILD!;
const opslag = "aimm-update";
export type Bevestiging = "ontgrendelen" | "vergrendelen" | "verversen";
type Update = { doel: string; url: string; actie?: Bevestiging; venster?: unknown };

function leesUpdate(): Update | undefined {
  if (typeof window === "undefined") return;
  const update = history.state?.[opslag];
  if (!update) return;
  const geldig = update.url === location.href;
  if (!geldig || !update.venster) wisUpdate();
  if (geldig) return update;
}

function wisUpdate() {
  const rest = { ...history.state };
  delete rest[opslag];
  history.replaceState(rest, "");
}

export function vensterOvergenomen() {
  if (!update?.venster) return;
  delete update.venster;
  wisUpdate();
}

export const update = leesUpdate();
export const voorHerladen = "aimm-voor-herladen";
let herladen = false;

export async function verzoek(url: string, init?: RequestInit, actie?: Bevestiging) {
  if (actie && update?.actie === actie) delete update.actie;
  const headers = new Headers(init?.headers);
  headers.set("X-AIMM-Build", versie);
  const antwoord = await fetch(url, { ...init, headers });
  const doel = antwoord.headers.get("X-AIMM-Build");
  if (antwoord.status !== 409 || !doel || doel === versie) return antwoord;

  if (!herladen) {
    const data: Update = { doel, url: location.href, actie };
    if (update?.url === data.url) data.venster = update.venster;
    window.dispatchEvent(new CustomEvent(voorHerladen, { detail: data }));
    try {
      if (update?.doel === doel) throw new Error("De vorige herlaadactie leverde dezelfde versie op.");
      // De huidige geschiedenisregel hoort bij dit tabblad en overleeft reload,
      // ook als de browser sessionStorage blokkeert.
      history.replaceState({ ...history.state, [opslag]: data }, "");
    } catch {
      const detail = "AIMM kan niet automatisch bijwerken. Controleer je invoer en herlaad dit tabblad.";
      window.alert(detail);
      // Een definitieve weigering beëindigt ook de automatische statuscontrole.
      return Response.json({ detail }, { status: 409 });
    }
    herladen = true;
    location.reload();
  }
  // De oude pagina mag geen fout tonen of het verzoek opnieuw proberen.
  return new Promise<Response>(() => {});
}
