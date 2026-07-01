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

export interface SharedTopic {
  topic: string;
  count: number;
}

export interface InsideJoke {
  phrase: string;
  count: number;
  first_seen: string;
  last_seen: string;
}

export interface RelationshipEdge {
  participant_a: string;
  participant_b: string;
  reply_count_a_to_b: number;
  reply_count_b_to_a: number;
  avg_reply_speed_a_to_b_minutes: number | null;
  avg_reply_speed_b_to_a_minutes: number | null;
  mentions_a_to_b: number;
  mentions_b_to_a: number;
  conversation_frequency: number;
  longest_conversation_messages: number;
  longest_conversation_duration_hours: number;
  mutual_engagement_score: number;
  support_score: number;
  conflict_score: number;
  shared_topics: SharedTopic[];
  inside_jokes: InsideJoke[];
}

export interface RelationshipGraph {
  nodes: string[];
  edges: RelationshipEdge[];
  centrality: Record<string, number>;
}

export interface TopicFrequency {
  topic: string;
  count: number;
}

export interface TopicTimeseriesPoint {
  month: string;
  counts: Record<string, number>;
}

export interface TopicsResult {
  topics: TopicFrequency[];
  timeseries: TopicTimeseriesPoint[];
  total_messages_analyzed: number;
  total_tagged_messages: number;
}

export interface TimelineEvent {
  date: string;
  category: string;
  participants: string[];
  snippet: string;
}

export async function getRelationships(chatId: number): Promise<RelationshipGraph> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/relationships`);
  return handle<RelationshipGraph>(res);
}

export async function getTopics(chatId: number): Promise<TopicsResult> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/topics`);
  return handle<TopicsResult>(res);
}

export async function getTimeline(chatId: number): Promise<TimelineEvent[]> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/timeline`);
  return handle<TimelineEvent[]>(res);
}

export interface ReportModeInfo {
  id: string;
  name: string;
  description: string;
}

export interface Report {
  id: number;
  chat_id: number;
  mode: string;
  provider: string;
  sections: Record<string, unknown>;
  created_at: string;
}

export interface ReportSummary {
  id: number;
  chat_id: number;
  mode: string;
  provider: string;
  created_at: string;
}

export interface GeneratePromptResponse {
  mode: string;
  chat_id: number;
  prompt: string;
}

export async function getReportModes(): Promise<ReportModeInfo[]> {
  const res = await fetch(`${API_URL}/api/reports/modes`);
  return handle<ReportModeInfo[]>(res);
}

export async function generateReport(
  chatId: number,
  mode: string,
  provider: "gemini" | "manual"
): Promise<Report | GeneratePromptResponse> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/reports/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode, provider }),
  });
  return handle<Report | GeneratePromptResponse>(res);
}

export async function submitManualReport(chatId: number, mode: string, rawResponse: string): Promise<Report> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/reports/manual`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode, raw_response: rawResponse }),
  });
  return handle<Report>(res);
}

export async function listReports(chatId: number): Promise<ReportSummary[]> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/reports`);
  return handle<ReportSummary[]>(res);
}

export async function getReport(reportId: number): Promise<Report> {
  const res = await fetch(`${API_URL}/api/reports/${reportId}`);
  return handle<Report>(res);
}

export function isPromptResponse(x: Report | GeneratePromptResponse): x is GeneratePromptResponse {
  return (x as GeneratePromptResponse).prompt !== undefined;
}

export interface HistoryTurn {
  role: "user" | "assistant";
  content: string;
}

export interface AskPromptResponse {
  chat_id: number;
  question: string;
  prompt: string;
}

export interface AskAnswerResponse {
  id: number;
  chat_id: number;
  question: string;
  answer: string;
  provider: string;
  created_at: string;
}

export async function askQuestion(
  chatId: number,
  question: string,
  provider: "gemini" | "manual",
  history: HistoryTurn[] = []
): Promise<AskAnswerResponse | AskPromptResponse> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, provider, history }),
  });
  return handle<AskAnswerResponse | AskPromptResponse>(res);
}

export async function submitManualAnswer(
  chatId: number,
  question: string,
  rawResponse: string
): Promise<AskAnswerResponse> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/ask/manual`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, raw_response: rawResponse }),
  });
  return handle<AskAnswerResponse>(res);
}

export async function getAskHistory(chatId: number): Promise<AskAnswerResponse[]> {
  const res = await fetch(`${API_URL}/api/chats/${chatId}/ask/history`);
  return handle<AskAnswerResponse[]>(res);
}

export function isAskPromptResponse(x: AskAnswerResponse | AskPromptResponse): x is AskPromptResponse {
  return (x as AskPromptResponse).prompt !== undefined;
}
