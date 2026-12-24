import { memo } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import styles from "./dialoog.module.css";

const UITBREIDINGEN = [remarkGfm];

/** Het antwoord als Markdown, zonder HTML of beelden. Alleen een verwijzing naar een meegegeven kaart is te openen; elke andere
    link blijft tekst, want de specialist kon haar niet openen en AIMM heeft haar niet gecontroleerd. */
export const Antwoord = memo(function Antwoord({ tekst, kaarten, open }: { tekst: string; kaarten: readonly string[]; open: (kaart: string) => void }) {
  return <div className={styles.antwoord}><Markdown remarkPlugins={UITBREIDINGEN} urlTransform={url => url} components={{
    a: ({ href = "", children }) => {
      const kaart = href.startsWith("aimm:") ? href.slice(5) : undefined;
      if (kaart && kaarten.includes(kaart)) return <button type="button" className={styles.verwijzing} onClick={() => open(kaart)}>{children}</button>;
      return <>{children} ({kaart ? "geen meegegeven kaart" : href})</>;
    },
    img: ({ alt }) => <>{alt}</>,
    table: ({ children }) => <div className="table-box"><table className="table">{children}</table></div>,
  }}>{tekst}</Markdown></div>;
});
