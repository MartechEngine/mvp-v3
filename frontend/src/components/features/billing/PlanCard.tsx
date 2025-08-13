"use client";

import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Plan } from '@/types/billing';

interface PlanCardProps {
  plan: Plan;
  onSelect?: (plan: Plan) => void;
  ctaLabel?: string;
  highlight?: boolean;
}

export function PlanCard({ plan, onSelect, ctaLabel = 'Get Started', highlight = false }: PlanCardProps) {
  const monthly = parseFloat(plan.price_monthly);
  const formatted = new Intl.NumberFormat('en-US', { style: 'currency', currency: plan.currency || 'USD' }).format(
    isFinite(monthly) ? monthly : 0
  );

  return (
    <Card
      className={
        'glass-card border-white/10 overflow-hidden transition-shadow duration-300 hover:shadow-lg h-full flex flex-col' +
        (highlight ? ' ring-2 ring-primary/40' : '')
      }
    >
      <div className="p-6 flex-1 flex flex-col">
        <div className="mb-2 text-sm uppercase tracking-wider text-muted-foreground">{plan.tier}</div>
        <h3 className="text-2xl font-semibold">{plan.name}</h3>

        <div className="mt-4">
          <div className="text-4xl font-bold">
            {formatted}
            <span className="text-base font-medium text-muted-foreground">/mo</span>
          </div>
        </div>

        <ul className="mt-6 space-y-2 text-sm text-muted-foreground">
          <li>
            <span className="font-medium text-foreground">{plan.allowed_projects}</span> projects
          </li>
          <li>
            <span className="font-medium text-foreground">{plan.monthly_credits}</span> credits/month
          </li>
          <li>{plan.can_purchase_credits ? 'Add-on credits available' : 'No add-on credits'}</li>
        </ul>

        <div className="mt-6">
          <Button className="w-full" variant={highlight ? 'default' : 'secondary'} onClick={() => onSelect?.(plan)}>
            {ctaLabel}
          </Button>
        </div>
      </div>
    </Card>
  );
}
