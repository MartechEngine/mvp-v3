import { useQuery, useMutation, useQueryClient, keepPreviousData } from '@tanstack/react-query';
import { toast } from 'react-hot-toast';

import { BillingService } from '@/lib/services/billing.service';
import {
  Plan,
  Subscription,
  CreditPurchaseRequest,
  CreditPurchaseInitiation,
  CreditLedgerEntry,
  BillingPaginated,
} from '@/types/billing';

// Key factory for Billing domain
export const billingKeys = {
  all: ['billing'] as const,
  plans: () => [...billingKeys.all, 'plans'] as const,
  subscription: () => [...billingKeys.all, 'subscription'] as const,
  history: () => [...billingKeys.all, 'history'] as const,
  historyList: (params: { page?: number; per_page?: number }) =>
    [...billingKeys.history(), params] as const,
};

// Fetch available plans
export function usePlans() {
  return useQuery<Plan[], Error>({
    queryKey: billingKeys.plans(),
    queryFn: () => BillingService.getPlans(),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

// Fetch current subscription
export function useSubscription() {
  return useQuery<Subscription | null, Error>({
    queryKey: billingKeys.subscription(),
    queryFn: () => BillingService.getSubscription(),
  });
}

// Fetch paginated billing history
export function useBillingHistory(params: { page?: number; per_page?: number } = { page: 1, per_page: 20 }) {
  return useQuery<BillingPaginated<CreditLedgerEntry>, Error>({
    queryKey: billingKeys.historyList(params),
    queryFn: () => BillingService.getBillingHistory(params),
    placeholderData: keepPreviousData,
  });
}

// Initiate a credit purchase (idempotent via header)
export function useInitiateCreditPurchase() {
  const queryClient = useQueryClient();

  return useMutation<
    CreditPurchaseInitiation,
    Error,
    { payload: CreditPurchaseRequest; idempotencyKey?: string }
  >({
    mutationFn: ({ payload, idempotencyKey }) =>
      BillingService.initiateCreditPurchase(payload, idempotencyKey),
    onSuccess: (data) => {
      toast.success(
        `Purchase initiated. Order: ${data.provider_order_id ?? 'pending'} | Credits: ${data.credits_to_be_granted}`
      );
      // Invalidate subscription and history to reflect any eventual updates
      queryClient.invalidateQueries({ queryKey: billingKeys.subscription() });
      queryClient.invalidateQueries({ queryKey: billingKeys.history() });
    },
    onError: (error) => {
      toast.error(`Failed to initiate purchase: ${error.message}`);
    },
  });
}
