'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState } from 'react';

interface QueryProviderProps {
  children: React.ReactNode;
}

export function QueryProvider({ children }: QueryProviderProps) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            // Keep data fresh for longer to avoid repeated network calls between navigations
            staleTime: 5 * 60 * 1000, // 5 minutes
            // Keep cache in memory longer to prevent GC thrash when navigating
            gcTime: 30 * 60 * 1000, // 30 minutes
            // Reduce surprise background refetching in dev
            refetchOnWindowFocus: false,
            refetchOnMount: false,
            refetchOnReconnect: false,
            retry: 1,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
}
