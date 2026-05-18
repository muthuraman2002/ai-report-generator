import { useMutation } from '@tanstack/react-query';
import { FileUp } from 'lucide-react';
import { ChangeEvent, useState } from 'react';
import { apiFetch } from '../../api/client';

export function DocumentUpload() {
  const [filename, setFilename] = useState<string | null>(null);
  const upload = useMutation({
    mutationFn: (file: File) => {
      const form = new FormData();
      form.append('file', file);
      return apiFetch<{ document_id: string; status: string }>('/documents/upload', {
        method: 'POST',
        body: form
      });
    }
  });

  const change = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setFilename(file.name);
    upload.mutate(file);
  };

  return (
    <section className="rounded border border-slate-200 bg-white p-4">
      <div className="mb-3 flex items-center gap-2">
        <FileUp size={18} className="text-brand" />
        <h2 className="text-base font-semibold">ERP Documents</h2>
      </div>
      <label className="grid cursor-pointer place-items-center rounded border border-dashed border-slate-300 px-4 py-8 text-center text-sm text-slate-600">
        <input type="file" accept="application/pdf" onChange={change} className="sr-only" />
        Upload PDF for RAG indexing
      </label>
      {filename && <p className="mt-3 text-xs text-slate-500">{filename}</p>}
      {upload.isPending && <p className="mt-2 text-sm text-slate-600">Indexing document...</p>}
      {upload.data && <p className="mt-2 text-sm text-brand">Ready: {upload.data.document_id}</p>}
      {upload.error && <p className="mt-2 text-sm text-red-700">{upload.error.message}</p>}
    </section>
  );
}
