"use client";

import { CreditLedgerEntry } from '@/types/billing';
import { Skeleton } from '@/components/ui/skeleton';

interface BillingHistoryTableProps {
  items: CreditLedgerEntry[] | undefined;
  loading?: boolean;
}

export function BillingHistoryTable({ items, loading }: BillingHistoryTableProps) {
  if (loading) {
    return (
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-muted-foreground border-b border-white/10">
              <th className="py-3 pr-4">Date</th>
              <th className="py-3 pr-4">Action</th>
              <th className="py-3 pr-4">Amount</th>
              <th className="py-3">Description</th>
            </tr>
          </thead>
          <tbody>
            {Array.from({ length: 5 }).map((_, i) => (
              <tr key={i} className="border-b border-white/5">
                <td className="py-3 pr-4"><Skeleton className="h-4 w-40" /></td>
                <td className="py-3 pr-4"><Skeleton className="h-4 w-24" /></td>
                <td className="py-3 pr-4"><Skeleton className="h-4 w-20" /></td>
                <td className="py-3"><Skeleton className="h-4 w-64" /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  if (!items || items.length === 0) {
    return (
      <div className="text-sm text-muted-foreground">No billing history yet.</div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-muted-foreground border-b border-white/10">
            <th className="py-3 pr-4">Date</th>
            <th className="py-3 pr-4">Action</th>
            <th className="py-3 pr-4">Amount</th>
            <th className="py-3">Description</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id} className="border-b border-white/5">
              <td className="py-3 pr-4">{new Date(item.created_at).toLocaleString()}</td>
              <td className="py-3 pr-4">{item.action_type}</td>
              <td className="py-3 pr-4">{item.amount}</td>
              <td className="py-3">{item.description ?? ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
