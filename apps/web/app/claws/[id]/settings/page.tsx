import { SettingsPage } from "@/components/settings-page";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    return <SettingsPage agentId={id} />;
}
