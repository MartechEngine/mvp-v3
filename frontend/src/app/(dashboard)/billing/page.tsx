"use client";

import { useState, useMemo } from 'react';
import { useSubscription, useBillingHistory, useInitiateCreditPurchase } from '@/hooks/useBilling';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { AlertCircle, CheckCircle, ShoppingCart } from 'lucide-react';
import { BillingHistoryTable } from '@/components/features/billing/BillingHistoryTable';
import Link from 'next/link';

export default function BillingPage() {
  const { data: subscription, isLoading: isSubscriptionLoading, isError: isSubscriptionError } = useSubscription();

  const [page, setPage] = useState(1);
  const per_page = 20;
  const { data: history, isLoading: isHistoryLoading, isError: isHistoryError } = useBillingHistory({ page, per_page });

  const { mutate: initiatePurchase, isPending: isPurchasing } = useInitiateCreditPurchase();

  const canPurchase = !!subscription?.plan?.can_purchase_credits;
  const trialActive = useMemo(() => {
    if (!subscription?.trial_ends_at) return false;
    const ends = new Date(subscription.trial_ends_at).getTime();
    return ends > Date.now();
  }, [subscription?.trial_ends_at]);

  const onPurchase = (amountUsd: number) => {
    const idempotencyKey = typeof crypto !== 'undefined' && 'randomUUID' in crypto ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`;
    initiatePurchase({ payload: { amount_usd: amountUsd }, idempotencyKey });
  };

  if (isSubscriptionLoading) return <BillingPageSkeleton />;

  if (isSubscriptionError)
    return (
      <div className="max-w-5xl mx-auto px-4 py-8">
        <Alert variant="destructive" className="glass-card border-white/10">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Failed to load subscription</AlertTitle>
          <AlertDescription>Please refresh the page.</AlertDescription>
        </Alert>
      </div>
    );

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-8">
      {/* Current Plan */}
      <Card className="glass-card border-white/10">
        <CardHeader>
          <CardTitle>Current Plan</CardTitle>
          <CardDescription>Your active subscription and status</CardDescription>
        </CardHeader>
        <CardContent>
          {subscription ? (
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <div>
                <div className="text-lg font-medium">{subscription.plan.name}</div>
                <div className="text-sm text-muted-foreground">Tier: {subscription.plan.tier}</div>
                {trialActive && (
                  <div className="mt-1 inline-flex items-center text-amber-500 text-sm">
                    <AlertCircle className="h-4 w-4 mr-1" />
                    Trial ends on {new Date(subscription.trial_ends_at as string).toLocaleDateString()}
                  </div>
                )}
              </div>
              <div className="text-sm text-muted-foreground">
                Projects: <span className="text-foreground font-medium">{subscription.plan.allowed_projects}</span> • Credits/mo: <span className="text-foreground font-medium">{subscription.plan.monthly_credits}</span>
              </div>
            </div>
          ) : (
            <div className="text-sm text-muted-foreground">No active subscription.</div>
          )}
        </CardContent>
      </Card>

      {/* Purchase Credits or Upgrade */}
      <Card className="glass-card border-white/10">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ShoppingCart className="h-5 w-5" /> Purchase Credits
          </CardTitle>
          <CardDescription>Buy additional credits to top up your balance</CardDescription>
        </CardHeader>
        <CardContent>
          {canPurchase ? (
            <div className="flex flex-wrap gap-3">
              {[10, 25, 50, 100].map((amt) => (
                <Button key={amt} onClick={() => onPurchase(amt)} disabled={isPurchasing}>
                  Buy ${amt}
                </Button>
              ))}
            </div>
          ) : (
            <Alert className="glass-card border-white/10">
              <AlertCircle className="h-4 w-4" />
              <AlertTitle>Upgrade to purchase credits</AlertTitle>
              <AlertDescription>
                You&apos;re currently on a trial plan. To buy add-on credits, please{' '}
                <Link href="/pricing" className="underline">upgrade your plan</Link>.
              </AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* Billing History */}
      <Card className="glass-card border-white/10">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CheckCircle className="h-5 w-5" /> Billing History
          </CardTitle>
          <CardDescription>All credit transactions in your account</CardDescription>
        </CardHeader>
        <CardContent>
          {isHistoryError ? (
            <Alert variant="destructive" className="glass-card border-white/10">
              <AlertCircle className="h-4 w-4" />
              <AlertTitle>Failed to load history</AlertTitle>
              <AlertDescription>Please try again.</AlertDescription>
            </Alert>
          ) : (
            <>
              <BillingHistoryTable items={history?.items} loading={isHistoryLoading} />
              <div className="mt-4 flex items-center justify-between text-sm">
                <div className="text-muted-foreground">
                  Page {history?.page ?? page} of {history?.pages ?? '-'} • Total {history?.total ?? '-'}
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    disabled={page <= 1 || isHistoryLoading}
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    disabled={!!history && page >= (history.pages || 1) || isHistoryLoading}
                    onClick={() => setPage((p) => p + 1)}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function BillingPageSkeleton() {
  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-8">
      {[0, 1, 2].map((i) => (
        <div key={i} className="glass-card border-white/10 rounded-lg p-6">
          <div className="space-y-3">
            <Skeleton className="h-5 w-40" />
            <Skeleton className="h-4 w-80" />
            <Skeleton className="h-20 w-full" />
          </div>
        </div>
      ))}
    </div>
  );
}
