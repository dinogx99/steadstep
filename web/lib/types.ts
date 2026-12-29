export type Locale = "en" | "ar";
export type PreferredTone = "supportive" | "strict" | "calm" | "humorous";
export type SubscriptionTier = "free" | "plus" | "pro";
export type InterventionType = "checkin" | "nudge" | "escalation" | "safety";
export type InterventionPattern = "perfectionism" | "burnout" | "distraction" | "fear_of_failure" | "low_energy";
export type NotificationChannel = "push" | "email" | "inapp";

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
  access_expires_in: number;
  refresh_expires_in: number;
}

export interface AuthUser {
  id: number;
  email: string;
  full_name: string | null;
}

export interface AuthResponse {
  user: AuthUser;
  tokens: AuthTokens;
}

export interface RegisterPayload {
  email: string;
  password: string;
  full_name?: string | null;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RefreshPayload {
  refresh_token: string;
}

export interface UserSettings {
  id: number;
  user_id: number;
  locale: Locale;
  timezone: string;
  preferred_tone: PreferredTone;
  quiet_hours_start: string | null;
  quiet_hours_end: string | null;
}

export interface UserSettingsUpdate {
  locale?: Locale;
  timezone?: string;
  preferred_tone?: PreferredTone;
  quiet_hours_start?: string | null;
  quiet_hours_end?: string | null;
}

export interface MeResponse {
  id: number;
  email: string;
  full_name: string | null;
  subscription_tier: SubscriptionTier;
  settings: UserSettings;
}

export interface Goal {
  id: number;
  user_id: number;
  title: string;
  description: string | null;
  target_date: string | null;
  is_completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface Habit {
  id: number;
  user_id: number;
  name: string;
  description: string | null;
  frequency: string;
  target_per_week: number | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface BehaviorProfile {
  id: number;
  user_id: number;
  computed_at: string;
  streak_goal_days: number;
  streak_habit_days: number;
  inactivity_days: number;
  avg_completion_hour_local: number | null;
  low_energy_window: Record<string, unknown>;
  flags: Record<string, unknown>;
  risk_level: number;
}

export interface Intervention {
  id: number;
  user_id: number;
  type: InterventionType;
  pattern: InterventionPattern | null;
  tone: PreferredTone;
  priority: number;
  title: string;
  message: string;
  channel: NotificationChannel;
  decided_at: string;
  scheduled_for: string;
  metadata: Record<string, unknown>;
}
