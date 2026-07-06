import { redirect } from "next/navigation";

import { CampaignSettings } from "@/components/CampaignSettings";
import { getCampaigns } from "@/lib/api";
import { getSessionToken } from "@/lib/auth";

export const metadata = { title: "Configuración de campaña — Metrika" };

export default async function CampanaConfigPage({
  searchParams,
}: {
  searchParams: Promise<{ c?: string }>;
}) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const params = await searchParams;
  const campanias = await getCampaigns(token);
  if (campanias.length === 0) redirect("/app");
  const campania = params.c
    ? (campanias.find((x) => x.id === Number(params.c)) ?? campanias[0])
    : campanias[0];

  return <CampaignSettings campania={campania} />;
}
