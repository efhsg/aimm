import { plaats } from "./cijferkenmerk";

export const Kaart = ({ id, waarde }: { id: string; waarde: string }) => <p {...plaats(id, waarde)}>{waarde}</p>;
