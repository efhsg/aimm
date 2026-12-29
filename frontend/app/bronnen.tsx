import { Fragment } from "react";
import type { Bron, Herkomst } from "./verdienkracht/model";

const teksten = ({ regels }: Bron) => regels.map(r => typeof r === "string" ? { tekst: r } : r);

/** Wie een gegeven leverde, wanneer en waar het na te lezen is, in de woorden van de uitkomst. */
export function Bronnen({ bronnen = [] }: { bronnen?: Bron[] }) {
  return bronnen.filter(b => b.regels.length > 0).map(bron => <p key={bron.kop ?? bron.naam}>{bron.kop && <strong>{bron.kop}</strong>}
    {teksten(bron).map(({ tekst, link, linktekst }, i) => <Fragment key={i}>{(i > 0 || bron.kop) && <br/>}
      {tekst.split("`").map((deel, n) => n % 2 ? <code key={n}>{deel}</code> : deel)}
      {link && <>{tekst && " · "}<a href={link} target="_blank" rel="noopener noreferrer">{linktekst}</a></>}</Fragment>)}</p>);
}

/** Dezelfde bronnen als tekst, een regel per bron. */
export const bronregels = (herkomst?: Herkomst) => herkomst?.bronnen?.filter(b => b.regels.length > 0).map(bron =>
  [bron.kop, ...teksten(bron).map(({ tekst, linktekst }) => [tekst.replaceAll("`", ""), linktekst].filter(Boolean).join(" · "))].filter(Boolean).join("; ")) ?? [];
