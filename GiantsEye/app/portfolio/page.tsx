import { FilterProvider } from "@/contexts/FilterContext";
import { PortfolioBuilder } from "./PortfolioBuilder";

export default function PortfolioPage() {
  return (
    <FilterProvider>
      <PortfolioBuilder />
    </FilterProvider>
  );
}
