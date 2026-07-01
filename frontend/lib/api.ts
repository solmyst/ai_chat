/**
 * Thin client for the FastAPI backend. Every function here maps 1:1 to a
 * backend/app/api route. Keep this the single place that knows the backend's
 * base URL and response shapes.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface UploadResult {
  chat_id: number;
  filename: string;
  source_platform: string;
  participants: string[];
  message_count: number;
  warning_count: number;
  warnings: string[];
  date_range: { start: string | null; end: string | null };
}

export interface ChatMessage {
  message_id: number;
  sender: string;
  timestamp: string;
  text: string;
  message_type: "text" | "media" | "deleted" | "system";
  mentions: string[];
  is_deleted: boolean;
  is_media: boolean;
  media_placeholder: string | null;
}

export interface ChatSummary {
  chat_id: number;
  filename: string;
  participants: string[];
  message_count: number;
  uploaded_at: string;
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail ?? `Request failed with status ${res.status}`);
  }
  return res.json();
}

export async function uploadChat(file: File): Promise<UploadResult> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_URL}/api/upload`, { method: "POST", body: formData });
  return handle<UploadResult>(res);
}

export async function listChats(): Promise<ChatSummary[]> {
  const res = await fetch(`${API_URL}/api/chats`);
  return handle<ChatSummary[]>(res);
}

export async function getMessages(
  chatId: number,
  limit = 200,
  offset = 0
): Promise<{ chat_id: number; total: number; messages: ChatMessage[] }> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/messages?limit=${limit}&offset=${offset}`);
  return handle(res);
}

export interface ParticipantStats {
  name: string;
  total_messages: number;
  text_messages: number;
  media_messages: number;
  deleted_messages: number;
  avg_message_length_chars: number;
  avg_reply_time_minutes: number | null;
  messages_per_day: number;
  active_days: number;
  hourly_distribution: Record<string, number>;
  weekday_distribution: Record<string, number>;
  active_hour: number | null;
  active_weekday: string | null;
  emoji_count: number;
  gif_count: number;
  voice_note_count: number;
  image_count: number;
  links_shared: number;
  questions_asked: number;
  questions_answered: number;
  conversation_starts: number;
  profanity_count: number;
  profanity_rate_per_100_messages: number;
  sentiment_score: number;
  typing_style: string[];
  longest_streak_days: number;
  longest_silence_hours: number | null;
}

export interface ChatOverview {
  total_messages: number;
  total_text_messages: number;
  total_media_messages: number;
  total_deleted_messages: number;
  total_system_messages: number;
  participants: string[];
  date_range: { start: string | null; end: string | null };
  total_days: number;
  most_active_participant: string | null;
  total_links: number;
  total_emojis: number;
}

export interface ChatAnalytics {
  overview: ChatOverview;
  participants: ParticipantStats[];
}

export async function getAnalytics(chatId: number): Promise<ChatAnalytics> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/analytics`);
  return handle<ChatAnalytics>(res);
}
