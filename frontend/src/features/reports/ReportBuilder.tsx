import { useMutation } from '@tanstack/react-query';
import { BarChart3, Play, ShieldCheck } from 'lucide-react';
import { FormEvent, useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { apiFetch } from '../../api/client';
import { ReportGenerateResponse } from '../../types/api';

export function ReportBuilder() {
  const [report, setReport] = useState<ReportGenerateResponse | null>(null);
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);

  const generate = useMutation({
    mutationFn: (payload: { prompt: string; collection: string; limit: number }) =>
      apiFetch<ReportGenerateResponse>('/reports/generate', {
        method: 'POST',
        body: JSON.stringify(payload)
      }),
    onSuccess: setReport
  });

  const run = useMutation({
    mutationFn: () =>
      apiFetch<{ rows: Record<string, unknown>[] }>('/reports/run', {
        method: 'POST',
        body: JSON.stringify({
          collection: report?.collection,
          pipeline: report?.pipeline,
          limit: 100
        })
      }),
    onSuccess: (data) => setRows(data.rows)
  });

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    generate.mutate({
      collection: String(form.get('collection')),
      prompt: String(form.get('prompt')),
      limit: Number(form.get('limit') ?? 100)
    });
  };

  const chartRows = rows.slice(0, 12).map((row, index) => ({
    name: String(row.name ?? row.status ?? row._id ?? index + 1),
    value: Number(row.total ?? row.count ?? row.amount ?? row.value ?? 0)
  }));

  return (
    <section className="rounded border border-slate-200 bg-white">
      <div className="border-b px-4 py-3">
        <h2 className="text-base font-semibold">Report Builder</h2>
        <p className="text-xs text-slate-500">Generate, validate, and run guarded MongoDB aggregations.</p>
      </div>
      <form onSubmit={submit} className="grid gap-3 p-4">
        <div className="grid grid-cols-[1fr_120px] gap-3">
          <input name="collection" defaultValue="orders" className="h-10 rounded border px-3 text-sm" />
          <input name="limit" type="number" defaultValue={100} min={1} max={1000} className="h-10 rounded border px-3 text-sm" />
        </div>
        <textarea
          name="prompt"
          className="min-h-24 rounded border px-3 py-2 text-sm"
          defaultValue="Show monthly revenue grouped by status for the current tenant."
        />
        <button className="inline-flex h-10 w-fit items-center gap-2 rounded bg-ink px-3 text-sm font-semibold text-white">
          <BarChart3 size={16} />
          Generate aggregation
        </button>
      </form>
      {generate.error && <div className="mx-4 mb-4 rounded bg-red-50 p-3 text-sm text-red-700">{generate.error.message}</div>}
      {report && (
        <div className="grid gap-4 border-t p-4">
          <div className="flex items-center gap-2 text-sm">
            <ShieldCheck size={18} className={report.validation.valid ? 'text-brand' : 'text-red-600'} />
            {report.validation.valid ? 'Validation passed' : report.validation.errors.join(', ')}
          </div>
          <pre className="max-h-56 overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-100">
            {JSON.stringify(report.pipeline, null, 2)}
          </pre>
          <button
            onClick={() => run.mutate()}
            disabled={!report.validation.valid || run.isPending}
            className="inline-flex h-10 w-fit items-center gap-2 rounded bg-brand px-3 text-sm font-semibold text-white disabled:opacity-50"
          >
            <Play size={16} />
            Run report
          </button>
        </div>
      )}
      {rows.length > 0 && (
        <div className="grid gap-4 border-t p-4">
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartRows}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#136f63" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <pre className="max-h-64 overflow-auto rounded bg-field p-3 text-xs">{JSON.stringify(rows, null, 2)}</pre>
        </div>
      )}
    </section>
  );
}
