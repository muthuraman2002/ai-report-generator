import React from 'react';
import { createRoot } from 'react-dom/client';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrainCircuit, LogOut } from 'lucide-react';
import './index.css';
import { ErrorBoundary } from '../components/ErrorBoundary';
import { LoginPanel } from '../features/auth/LoginPanel';
import { ChatInterface } from '../features/chat/ChatInterface';
import { TracePanel } from '../features/observability/TracePanel';
import { DocumentUpload } from '../features/rag/DocumentUpload';
import { ReportBuilder } from '../features/reports/ReportBuilder';
import { useSessionStore } from '../stores/sessionStore';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, staleTime: 15_000 },
    mutations: { retry: 0 }
  }
});

function Shell() {
  const token = useSessionStore((state) => state.token);
  const setToken = useSessionStore((state) => state.setToken);

  return (
    <main className="min-h-full">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-5 py-4">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded bg-brand text-white">
              <BrainCircuit size={22} />
            </div>
            <div>
              <h1 className="text-lg font-bold">AI ERP Reporting</h1>
              <p className="text-xs text-slate-500">RAG, agents, safe aggregations, and streaming summaries</p>
            </div>
          </div>
          {token ? (
            <button
              onClick={() => setToken(null)}
              className="inline-flex h-9 items-center gap-2 rounded border px-3 text-sm font-medium"
            >
              <LogOut size={16} />
              Sign out
            </button>
          ) : (
            <LoginPanel />
          )}
        </div>
      </header>
      <div className="mx-auto grid max-w-7xl grid-cols-1 gap-5 px-5 py-5 xl:grid-cols-[1.2fr_0.8fr]">
        <ChatInterface />
        <div className="grid content-start gap-5">
          <ReportBuilder />
          <DocumentUpload />
          <TracePanel />
        </div>
      </div>
    </main>
  );
}

function App() {
  return (
    <React.StrictMode>
      <QueryClientProvider client={queryClient}>
        <ErrorBoundary>
          <Shell />
        </ErrorBoundary>
      </QueryClientProvider>
    </React.StrictMode>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
