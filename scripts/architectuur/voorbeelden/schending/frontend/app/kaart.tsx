import {
  beeld, cijfer,
} from "./cijferkenmerk";  // A6: dit scherm benoemt een cijfer zelf

export const Kaart = ({ waarde }: { waarde: string }) => <p {...cijfer("Omzet", 2025)} {...beeld("Omzet", 2025)}>{waarde}</p>;
