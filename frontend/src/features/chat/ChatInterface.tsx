import { useMutation } from '@tanstack/react-query';
import { Bot, Send, UserRound } from 'lucide-react';
import { FormEvent, useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { apiFetch, streamChat } from '../../api/client';
import { useSessionStore } from '../../stores/sessionStore';
import { ChatMessage, Conversation } from '../../types/api';

export function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState('');
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const activeConversationId = useSessionStore((state) => state.activeConversationId);
  const setActiveConversationId = useSessionStore((state) => state.setActiveConversationId);

  const createConversation = useMutation({
    mutationFn: () =>
      apiFetch<Conversation>('/chat/conversations', {
        method: 'POST',
        body: JSON.stringify({ title: 'ERP report session' })
      }),
    onSuccess: (conversation) => setActiveConversationId(conversation._id)
  });

  useEffect(() => {
    if (!activeConversationId && !createConversation.isPending) {
      createConversation.mutate();
    }
  }, [activeConversationId, createConversation]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!draft.trim() || !activeConversationId || streaming) return;
    const userMessage = draft.trim();
    setDraft('');
    setError(null);
    setMessages((current) => [...current, { role: 'user', content: userMessage }, { role: 'assistant', content: '' }]);
    setStreaming(true);
    streamChat(
      activeConversationId,
      userMessage,
      (token) =>
        setMessages((current) => {
          const next = [...current];
          const last = next[next.length - 1];
          next[next.length - 1] = { ...last, content: `${last.content}${token}` };
          return next;
        }),
      (message) => {
        setError(message);
        setStreaming(false);
      },
      () => setStreaming(false)
    );
  };

  return (
    <section className="flex min-h-[620px] flex-col rounded border border-slate-200 bg-white">
      <div className="border-b px-4 py-3">
        <h2 className="text-base font-semibold">AI Reporting Assistant</h2>
        <p className="text-xs text-slate-500">Streaming ERP analysis with guarded tool execution.</p>
      </div>
      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <div className="grid h-full place-items-center text-center text-sm text-slate-500">
            Ask for a revenue report, inventory variance, invoice summary, or ERP policy lookup.
          </div>
        ) : (
          messages.map((message, index) => (
            <div key={index} className={`flex gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {message.role !== 'user' && <Bot className="mt-2 text-brand" size={20} />}
              <div
                className={`max-w-[78%] rounded p-3 text-sm leading-6 ${
                  message.role === 'user' ? 'bg-ink text-white' : 'bg-field text-ink'
                }`}
              >
                <ReactMarkdown>{message.content || (streaming ? 'Thinking...' : '')}</ReactMarkdown>
              </div>
              {message.role === 'user' && <UserRound className="mt-2 text-slate-500" size={20} />}
            </div>
          ))
        )}
        <div ref={endRef} />
      </div>
      {error && <div className="border-t border-red-100 bg-red-50 px-4 py-2 text-sm text-red-700">{error}</div>}
      <form onSubmit={submit} className="flex gap-2 border-t p-3">
        <textarea
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          className="min-h-12 flex-1 resize-none rounded border px-3 py-2 text-sm"
          placeholder="Ask for a report or ERP insight..."
        />
        <button
          disabled={streaming || !activeConversationId}
          className="inline-flex h-12 w-12 items-center justify-center rounded bg-brand text-white disabled:opacity-50"
          title="Send"
        >
          <Send size={18} />
        </button>
      </form>
    </section>
  );
}
