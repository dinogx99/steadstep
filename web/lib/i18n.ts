import type { Locale } from "./types";

export const LOCALE_STORAGE_KEY = "steadstep.locale";

const dictionary = {
  en: {
    appName: "Steadstep",
    appTagline: "Daily goals, habits and bilingual check-ins.",
    navHome: "Home",
    navDashboard: "Dashboard",
    navAI: "Check-ins",
    navSettings: "Settings",
    navLogin: "Login",
    navRegister: "Register",
    navLogout: "Logout",
    switchLocale: "AR",
    loading: "Loading...",
    loadingSession: "Checking your session...",
    landingHeadline: "See how your routine changes over time.",
    landingBody:
      "Log a habit, follow your streak, and get a short check-in in English or Arabic.",
    landingPrimary: "Start Now",
    landingSecondary: "Open Dashboard",
    landingSafetyNote:
      "Steadstep is a coaching platform, not clinical care. If you are in immediate danger, contact local emergency services.",
    loginTitle: "Login",
    loginSubtitle: "Continue your Steadstep journey.",
    registerTitle: "Create Account",
    registerSubtitle: "Start with one account and unlock your plan.",
    emailLabel: "Email",
    passwordLabel: "Password",
    fullNameLabel: "Full Name",
    submitLogin: "Sign In",
    submitRegister: "Create Account",
    haveAccount: "Already have an account?",
    noAccount: "New to Steadstep?",
    goLogin: "Go to Login",
    goRegister: "Go to Register",
    authErrorDefault: "Unable to complete this request.",
    dashboardTitle: "Dashboard",
    dashboardSubtitle: "Your current account snapshot.",
    planLabel: "Plan",
    goalsLabel: "Goals",
    habitsLabel: "Habits",
    openAI: "View check-ins",
    openSettings: "Open Settings",
    settingsTitle: "Settings",
    settingsSubtitle: "Update your locale, timezone, and coaching tone.",
    localeLabel: "Language",
    timezoneLabel: "Timezone",
    toneLabel: "Preferred Tone",
    quietStartLabel: "Quiet Hours Start",
    quietEndLabel: "Quiet Hours End",
    saveSettings: "Save Settings",
    saving: "Saving...",
    saved: "Saved successfully.",
    toneSupportive: "Supportive",
    toneStrict: "Strict",
    toneCalm: "Calm",
    toneHumorous: "Humorous",
    aiTitle: "Daily check-in",
    aiSubtitle: "Run a check-in and review recent interventions.",
    runCheckIn: "Run Check-in",
    runningCheckIn: "Running...",
    noInterventions: "No interventions yet.",
    interventionsTitle: "Recent Interventions",
    behaviorProfileTitle: "Behavior Profile",
    interventionType: "Type",
    interventionTone: "Tone",
    interventionPattern: "Pattern",
    interventionScheduled: "Scheduled",
    interventionDecided: "Decided",
    riskLevel: "Inactivity score",
    streakGoal: "Goal Streak",
    streakHabit: "Habit Streak",
    inactivityDays: "Inactivity Days",
    avgHour: "Avg Completion Hour",
    flags: "Flags",
  },
  ar: {
    appName: "ستيدستب",
    appTagline: "أهداف يومية وعادات ومتابعة بلغتين.",
    navHome: "الرئيسية",
    navDashboard: "لوحة التحكم",
    navAI: "المتابعة",
    navSettings: "الإعدادات",
    navLogin: "تسجيل الدخول",
    navRegister: "إنشاء حساب",
    navLogout: "تسجيل الخروج",
    switchLocale: "EN",
    loading: "جارٍ التحميل...",
    loadingSession: "جارٍ التحقق من الجلسة...",
    landingHeadline: "حافظ على الاستمرارية بمساءلة تكيفية.",
    landingBody:
      "تابع الأهداف والعادات، شغّل جلسات المتابعة، واحصل على تدخلات مناسبة لنمطك السلوكي بالإنجليزية والعربية.",
    landingPrimary: "ابدأ الآن",
    landingSecondary: "افتح لوحة التحكم",
    landingSafetyNote:
      "ستيدستب منصة تدريب سلوكي وليست رعاية علاجية. إذا كنت في خطر فوري فاتصل بخدمات الطوارئ المحلية.",
    loginTitle: "تسجيل الدخول",
    loginSubtitle: "واصل رحلتك مع ستيدستب.",
    registerTitle: "إنشاء حساب",
    registerSubtitle: "ابدأ بحساب واحد ثم فعّل الخطة المناسبة.",
    emailLabel: "البريد الإلكتروني",
    passwordLabel: "كلمة المرور",
    fullNameLabel: "الاسم الكامل",
    submitLogin: "دخول",
    submitRegister: "إنشاء الحساب",
    haveAccount: "لديك حساب بالفعل؟",
    noAccount: "جديد في ستيدستب؟",
    goLogin: "اذهب إلى تسجيل الدخول",
    goRegister: "اذهب إلى إنشاء حساب",
    authErrorDefault: "تعذر إكمال الطلب.",
    dashboardTitle: "لوحة التحكم",
    dashboardSubtitle: "ملخص حسابك الحالي.",
    planLabel: "الخطة",
    goalsLabel: "الأهداف",
    habitsLabel: "العادات",
    openAI: "اعرض المتابعات",
    openSettings: "افتح الإعدادات",
    settingsTitle: "الإعدادات",
    settingsSubtitle: "حدّث اللغة والمنطقة الزمنية ونبرة التدريب.",
    localeLabel: "اللغة",
    timezoneLabel: "المنطقة الزمنية",
    toneLabel: "النبرة المفضلة",
    quietStartLabel: "بداية الساعات الهادئة",
    quietEndLabel: "نهاية الساعات الهادئة",
    saveSettings: "حفظ الإعدادات",
    saving: "جارٍ الحفظ...",
    saved: "تم الحفظ بنجاح.",
    toneSupportive: "داعم",
    toneStrict: "حازم",
    toneCalm: "هادئ",
    toneHumorous: "مرح",
    aiTitle: "المتابعة اليومية",
    aiSubtitle: "شغّل جلسة تحقق وراجع التدخلات الأخيرة.",
    runCheckIn: "تشغيل جلسة تحقق",
    runningCheckIn: "جارٍ التنفيذ...",
    noInterventions: "لا توجد تدخلات بعد.",
    interventionsTitle: "التدخلات الأخيرة",
    behaviorProfileTitle: "الملف السلوكي",
    interventionType: "النوع",
    interventionTone: "النبرة",
    interventionPattern: "النمط",
    interventionScheduled: "الموعد",
    interventionDecided: "وقت القرار",
    riskLevel: "مستوى الخطر",
    streakGoal: "سلسلة الأهداف",
    streakHabit: "سلسلة العادات",
    inactivityDays: "أيام عدم النشاط",
    avgHour: "متوسط ساعة الإكمال",
    flags: "الإشارات",
  },
} as const;

export type TranslationKey = keyof typeof dictionary.en;

export function isLocale(value: string): value is Locale {
  return value === "en" || value === "ar";
}

export function getStoredLocale(): Locale {
  if (typeof window === "undefined") {
    return "en";
  }
  const raw = window.localStorage.getItem(LOCALE_STORAGE_KEY);
  if (raw && isLocale(raw)) {
    return raw;
  }
  return "en";
}

export function setStoredLocale(locale: Locale): void {
  if (typeof window === "undefined") {
    return;
  }
  window.localStorage.setItem(LOCALE_STORAGE_KEY, locale);
}

export function t(locale: Locale, key: TranslationKey): string {
  return dictionary[locale][key] ?? dictionary.en[key];
}
