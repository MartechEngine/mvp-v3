import type { Metadata } from 'next';
import PricingClient from './PricingClient';

export const metadata: Metadata = {
  title: 'Pricing — MartechEngine',
  description: 'Simple, transparent pricing for MartechEngine plans.',
};

export default function PricingPage() {
  return <PricingClient />;
}
