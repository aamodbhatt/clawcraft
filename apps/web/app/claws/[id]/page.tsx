import { ClawDetailPage } from "@/components/claw-detail-page";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    return <ClawDetailPage agentId={id} />;
}
