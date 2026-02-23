import { HelpTip } from "@/components/ui/help-tip";

export function SectionHeader({
  title,
  description,
  tip,
  action,
}: {
  title: string;
  description?: string;
  tip?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="mb-4 flex items-start justify-between gap-3">
      <div>
        <div className="flex items-center gap-2">
          <h2>{title}</h2>
          {tip ? <HelpTip text={tip} /> : null}
        </div>
        {description ? <p className="mt-1">{description}</p> : null}
      </div>
      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}
