import { apiClient } from '@/lib/api/client';
import { ApiSuccessResponse } from '@/types/api';
import {
  Plan,
  Subscription,
  CreditPurchaseRequest,
  CreditPurchaseInitiation,
  CreditLedgerEntry,
  BillingPaginated,
} from '@/types/billing';

const BILLING_API_URL = '/api/v1/billing';

export class BillingService {
  static async getPlans(): Promise<Plan[]> {
    const res = await apiClient.get<ApiSuccessResponse<Plan[]>>(`${BILLING_API_URL}/plans`);
    return res.data.data;
  }

  static async getSubscription(): Promise<Subscription | null> {
    const res = await apiClient.get<ApiSuccessResponse<Subscription | null>>(
      `${BILLING_API_URL}/subscription`
    );
    return res.data.data;
  }

  static async initiateCreditPurchase(
    payload: CreditPurchaseRequest,
    idempotencyKey?: string
  ): Promise<CreditPurchaseInitiation> {
    const res = await apiClient.post<ApiSuccessResponse<CreditPurchaseInitiation>>(
      `${BILLING_API_URL}/credits/purchase`,
      payload,
      {
        headers: idempotencyKey ? { 'Idempotency-Key': idempotencyKey } : undefined,
      }
    );
    return res.data.data;
  }

  static async getBillingHistory(params: {
    page?: number;
    per_page?: number;
  }): Promise<BillingPaginated<CreditLedgerEntry>> {
    const res = await apiClient.get<ApiSuccessResponse<BillingPaginated<CreditLedgerEntry>>>(
      `${BILLING_API_URL}/history`,
      { params }
    );
    return res.data.data;
  }
}
