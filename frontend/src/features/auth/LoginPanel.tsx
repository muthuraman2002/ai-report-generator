import { useMutation } from '@tanstack/react-query';
import { LockKeyhole } from 'lucide-react';
import { FormEvent } from 'react';
import { apiFetch } from '../../api/client';
import { useSessionStore } from '../../stores/sessionStore';

export function LoginPanel() {
  const setToken = useSessionStore((state) => state.setToken);
  const mutation = useMutation({
    mutationFn: (payload: { email: string; password: string }) =>
      apiFetch<{ access_token: string }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify(payload)
      }),
    onSuccess: (data) => setToken(data.access_token)
  });

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    mutation.mutate({
      email: String(form.get('email')),
      password: String(form.get('password'))
    });
  };

  return (
    <form onSubmit={submit} className="flex items-end gap-2">
      <label className="grid gap-1 text-xs font-medium">
        Email
        <input name="email" type="email" defaultValue="admin@example.com" className="h-9 rounded border px-3" />
      </label>
      <label className="grid gap-1 text-xs font-medium">
        Password
        <input name="password" type="password" defaultValue="demo-password" className="h-9 rounded border px-3" />
      </label>
      <button className="inline-flex h-9 items-center gap-2 rounded bg-ink px-3 text-sm font-semibold text-white">
        <LockKeyhole size={16} />
        Sign in
      </button>
    </form>
  );
}
