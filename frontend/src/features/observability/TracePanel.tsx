import { useQuery } from '@tanstack/react-query';
import { Activity } from 'lucide-react';
import { apiFetch } from '../../api/client';
import { TraceItem } from '../../types/api';

export function TracePanel({ workflowId }: { workflowId?: string }) {
  const query = useQuery({
    queryKey: ['trace', workflowId],
    queryFn: () => apiFetch<{ items: TraceItem[] }>(`/observability/traces/${workflowId}`),
    enabled: Boolean(workflowId),
    retry: 1
  });

  return (
    <section className="rounded border border-slate-200 bg-white p-4">
      <div className="mb-3 flex items-center gap-2">
        <Activity size={18} className="text-accent" />
        <h2 className="text-base font-semibold">Workflow Trace</h2>
      </div>
      {!workflowId && <p className="text-sm text-slate-500">Generate a workflow to inspect trace events.</p>}
      {query.data?.items.map((item, index) => (
        <div key={index} className="border-t py-2 text-sm">
          <div className="flex justify-between font-medium">
            <span>{item.stage}</span>
            <span>{item.elapsed_ms} ms</span>
          </div>
          <pre className="mt-1 overflow-auto text-xs text-slate-500">{JSON.stringify(item.payload, null, 2)}</pre>
        </div>
      ))}
    </section>
  );
}
