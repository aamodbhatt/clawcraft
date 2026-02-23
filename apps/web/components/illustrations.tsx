export function OnboardingIllustration() {
  return (
    <svg viewBox="0 0 480 280" className="h-auto w-full max-w-md" fill="none" aria-hidden>
      <rect x="20" y="34" width="440" height="212" rx="18" className="fill-panel-subtle stroke-border" />
      <rect x="48" y="62" width="140" height="12" rx="6" className="fill-accent/30" />
      <rect x="48" y="86" width="220" height="10" rx="5" className="fill-border" />
      <rect x="48" y="108" width="186" height="10" rx="5" className="fill-border" />
      <rect x="48" y="146" width="116" height="78" rx="10" className="fill-panel stroke-border" />
      <rect x="182" y="146" width="116" height="78" rx="10" className="fill-panel stroke-border" />
      <rect x="316" y="146" width="116" height="78" rx="10" className="fill-panel stroke-border" />
      <path d="M106 184h0.1M240 184h0.1M374 184h0.1" stroke="currentColor" strokeWidth="18" strokeLinecap="round" className="text-accent/70" />
    </svg>
  );
}

export function EmptyStateIllustration() {
  return (
    <svg viewBox="0 0 360 220" className="h-auto w-full max-w-xs" fill="none" aria-hidden>
      <rect x="30" y="38" width="300" height="148" rx="16" className="fill-panel-subtle stroke-border" />
      <path d="M74 86h212M74 110h180M74 134h128" className="stroke-border" strokeWidth="10" strokeLinecap="round" />
      <circle cx="276" cy="146" r="28" className="fill-accent-soft stroke-border" />
      <path d="M264 147l8 8 16-16" className="stroke-accent" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function SuccessIllustration() {
  return (
    <svg viewBox="0 0 360 220" className="h-auto w-full max-w-xs" fill="none" aria-hidden>
      <rect x="42" y="30" width="276" height="160" rx="20" className="fill-panel-subtle stroke-border" />
      <circle cx="180" cy="110" r="46" className="fill-accent-soft stroke-accent/40" />
      <path d="M158 110l16 16 30-30" className="stroke-accent" strokeWidth="8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
