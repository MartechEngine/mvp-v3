"use client";

import { usePlans } from '@/hooks/useBilling';
import { PlanCard } from '@/components/features/billing/PlanCard';
import { Skeleton } from '@/components/ui/skeleton';
import { useRouter } from 'next/navigation';

export default function PricingClient() {
  const { data, isLoading, error } = usePlans();
  const router = useRouter();

  const onSelectPlan = () => {
    router.push('/signup');
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-12">
      <div className="text-center mb-10">
        <h1 className="text-4xl font-bold tracking-tight">Simple pricing</h1>
        <p className="mt-2 text-muted-foreground">Choose a plan that fits your needs. Upgrade anytime.</p>
      </div>

      {isLoading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {[...Array(2)].map((_, i) => (
            <div key={i} className="glass-card border border-white/10 rounded-lg p-6">
              <div className="space-y-4">
                <Skeleton className="h-4 w-24" />
                <Skeleton className="h-8 w-48" />
                <Skeleton className="h-10 w-full" />
                <div className="space-y-2">
                  <Skeleton className="h-4 w-64" />
                  <Skeleton className="h-4 w-56" />
                  <Skeleton className="h-4 w-40" />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="glass-card border-white/10 rounded-lg p-6 text-sm text-red-500">
          Failed to load plans. Please refresh the page.
        </div>
      )}

      {data && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {data.map((plan) => (
            <PlanCard
              key={plan.id}
              plan={plan}
              onSelect={onSelectPlan}
              ctaLabel={plan.tier?.toLowerCase().includes('free') ? 'Start Free' : 'Get Pro'}
              highlight={plan.tier?.toLowerCase().includes('pro')}
            />
          ))}
        </div>
      )}
    </div>
  );
}
