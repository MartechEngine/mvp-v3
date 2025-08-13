// Frontend types for Billing API (Phase 4.5)
// Mirrors backend schemas in `backend/app/schemas/billing_schemas.py`

export interface Plan {
  id: string; // UUID
  name: string;
  tier: string; // PlanTier (string enum on backend)
  price_monthly: string; // Decimal serialized as string
  currency: string; // e.g., "USD"
  allowed_projects: number;
  monthly_credits: number;
  can_purchase_credits: boolean;
}

export interface Subscription {
  id: string; // UUID
  status: string; // SubscriptionStatus (string enum on backend)
  trial_ends_at: string | null; // ISO 8601 or null
  plan: Plan;
}

export interface CreditPurchaseRequest {
  // Backend expects Decimal; send as number in JSON
  amount_usd: number;
}

export interface CreditPurchaseInitiation {
  purchase_id: string; // UUID
  provider_order_id: string;
  amount: string; // Decimal serialized as string
  currency: string; // e.g., "USD"
  credits_to_be_granted: number;
  payment_url: string | null;
  expires_at: string | null; // ISO 8601 or null
}

export interface CreditLedgerEntry {
  id: string; // UUID
  amount: number;
  action_type: string; // CreditActionType (string enum on backend)
  description?: string | null;
  created_at: string; // ISO 8601
}

// Backend PaginatedResponse shape used by billing history
export interface BillingPaginated<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}
