import { createContext, useContext, useState, type ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "./api";
import type { Organization, Paginated } from "./types";

interface OrgState {
  orgs: Organization[];
  currentId: number | null;
  setCurrentId: (id: number) => void;
  current: Organization | null;
  loading: boolean;
}

const OrgContext = createContext<OrgState | null>(null);

function unwrap<T>(data: Paginated<T> | T[]): T[] {
  return Array.isArray(data) ? data : data.results;
}

export function OrgProvider({ children }: { children: ReactNode }) {
  const [currentId, setCurrentId] = useState<number | null>(null);
  const { data, isLoading } = useQuery({
    queryKey: ["organizations"],
    queryFn: async () => {
      const res = await api.get("/organizations/");
      return unwrap<Organization>(res.data);
    },
  });

  const orgs = data ?? [];
  const resolvedId = currentId ?? orgs[0]?.id ?? null;
  const current = orgs.find((o) => o.id === resolvedId) ?? null;

  return (
    <OrgContext.Provider
      value={{ orgs, currentId: resolvedId, setCurrentId, current, loading: isLoading }}
    >
      {children}
    </OrgContext.Provider>
  );
}

export function useOrg() {
  const ctx = useContext(OrgContext);
  if (!ctx) throw new Error("useOrg outside provider");
  return ctx;
}

export { unwrap };
