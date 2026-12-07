# -*- coding: utf-8 -*-
"""Persian UI catalog (source English → fa). Whitelist-backed; no dynamic eval."""

from __future__ import annotations

# Keep keys identical to English source strings used with tr()/t().
FA: dict[str, str] = {
    "GeoDoctor AI": "GeoDoctor AI",
    "&GeoDoctor AI": "GeoDoctor AI",
    "Open GeoDoctor AI": "باز کردن GeoDoctor AI",
    "Back": "بازگشت",
    "Back to workflow": "بازگشت به جریان کار",
    "Settings": "تنظیمات",
    "Account": "حساب",
    "Help": "راهنما",
    "Data": "داده",
    "Rules": "قواعد",
    "Check": "بررسی",
    "Fix": "اصلاح",
    "Report": "گزارش",
    "Cancel": "لغو",
    "Idle": "آماده",
    "Language": "زبان",
    "Interface language": "زبان رابط",
    "Apply language": "اعمال زبان",
    "Persian (فارسی)": "فارسی",
    "English": "English",
    "Language updated.": "زبان به‌روز شد.",
    "Layout direction and labels updated.": "جهت چیدمان و برچسب‌ها به‌روز شدند.",
    "Welcome to GeoDoctor AI": "به GeoDoctor AI خوش آمدید",
    "Use the dock flow: Data → Rules → Check → Fix → Report.\n"
    "Free offline checks and reports need no account.\n"
    "Source data is never modified; fixes write to a new GeoPackage.": (
        "مسیر کار: داده ← قواعد ← بررسی ← اصلاح ← گزارش.\n"
        "بررسی و گزارش رایگان آفلاین نیاز به حساب ندارد.\n"
        "داده منبع هرگز تغییر نمی‌کند؛ اصلاحات فقط در GeoPackage جدید نوشته می‌شوند."
    ),
    "Select project layers to include:": "لایه‌های پروژه را برای بررسی انتخاب کنید:",
    "Domain pack preset:": "پیش‌فرض دامنه:",
    "Custom": "سفارشی",
    "Urban parcels": "قطعات شهری",
    "Land use": "کاربری زمین",
    "Roads": "معابر",
    "Water network": "شبکه آب",
    "Survey deliverable": "تحویل نقشه‌برداری",
    "Apply inactive presets": "اعمال پیش‌فرض‌ها (غیرفعال)",
    "Profile selected": "پروفایل لایه‌های انتخاب‌شده",
    "Profile summary": "خلاصه پروفایل",
    "Layer": "لایه",
    "CRS": "سیستم مختصات",
    "Geometry": "هندسه",
    "Features": "عوارض",
    "No profile yet. Select layers, then run profiling.": "هنوز پروفایلی نیست. لایه‌ها را انتخاب کنید و پروفایل را اجرا کنید.",
    "Configure rules manually, or paste a specification for optional AI extraction.": (
        "قواعد را دستی تنظیم کنید، یا مشخصات را برای استخراج اختیاری با AI بچسبانید."
    ),
    "Paste structured specification text here (CRS, fields, topology, …).": (
        "متن مشخصات ساخت‌یافته را اینجا بچسبانید (CRS، فیلدها، توپولوژی، …)."
    ),
    "Show what would be sent": "پیش‌نمایش ارسال",
    "Extract with AI…": "استخراج با AI…",
    "Add rule": "افزودن قاعده",
    "Activate selected AI rules": "فعال‌سازی قواعد AI انتخاب‌شده",
    "Active": "فعال",
    "Type": "نوع",
    "Target": "هدف",
    "Severity": "شدت",
    "Origin": "مبدأ",
    "Manual checks (from AI / unmatched clauses)": "بررسی‌های دستی (از AI / بندهای بدون تطبیق)",
    "Manual rules work offline. AI proposals stay inactive until you activate them. "
    "Configure your own AI endpoint in Settings.": (
        "قواعد دستی آفلاین کار می‌کنند. پیشنهادهای AI تا فعال‌سازی شما خاموش می‌مانند. "
        "اندپوینت AI خود را در تنظیمات تعریف کنید."
    ),
    "Run checks": "اجرای بررسی‌ها",
    "Rule": "قاعده",
    "Feature": "عارضه",
    "Evidence": "شواهد",
    "Review": "بازبینی",
    "Summary: pass — | fail — | manual — | not checked —": (
        "خلاصه: قبول — | رد — | دستی — | بررسی‌نشده —"
    ),
    "No findings yet. Double-click a finding later to zoom to the feature.": (
        "هنوز یافته‌ای نیست. بعداً با دوبارکلیک روی یافته به عارضه زوم کنید."
    ),
    "Safe fixes write to a new GeoPackage only — never the source.": (
        "اصلاح امن فقط روی GeoPackage جدید نوشته می‌شود — هرگز روی منبع."
    ),
    "Preview Persian cleanup": "پیش‌نمایش پاکسازی فارسی",
    "Preview makeValid for invalid geoms": "پیش‌نمایش makeValid برای هندسه‌های نامعتبر",
    "Preview (before → after)": "پیش‌نمایش (قبل → بعد)",
    "Use": "استفاده",
    "Field": "فیلد",
    "Old": "قدیم",
    "New": "جدید",
    "Output: (choose GeoPackage path)": "خروجی: (مسیر GeoPackage را انتخاب کنید)",
    "Output: {p}": "خروجی: {p}",
    "Browse…": "مرور…",
    "I confirm apply to a COPY only": "تأیید می‌کنم فقط روی یک کپی اعمال شود",
    "Apply selected fixes": "اعمال اصلاحات انتخاب‌شده",
    "Change log": "گزارش تغییرات",
    "Timestamp": "زمان",
    "Preview fixes, confirm copy-only, then write a new GeoPackage.": (
        "اصلاحات را پیش‌نمایش کنید، کپی‌بودن را تأیید کنید، سپس GeoPackage جدید بنویسید."
    ),
    "Checks run on your computer. This report is not an official certification.": (
        "بررسی‌ها روی رایانه شما اجرا می‌شوند. این گزارش گواهی رسمی نیست."
    ),
    "Refresh from last check": "بروزرسانی از آخرین بررسی",
    "Export HTML": "خروجی HTML",
    "Export CSV": "خروجی CSV",
    "Official PDF/DOCX…": "PDF/DOCX رسمی…",
    "FILL_IN: official sealed PDF after server pipeline + go/no-go + credits.": (
        "FILL_IN: PDF مهرشده رسمی پس از پایپلاین سرور + go/no-go + اعتبار."
    ),
    "Requirement": "الزام",
    "Status": "وضعیت",
    "Run checks first, then export free HTML/CSV.": "ابتدا بررسی را اجرا کنید، سپس HTML/CSV رایگان بگیرید.",
    "AI provider (your own / local OpenAI-compatible API)": (
        "ارائه‌دهنده AI (API سازگار با OpenAI متعلق به خودتان / محلی)"
    ),
    "Base URL": "آدرس پایه",
    "Model": "مدل",
    "Store API key in QgsAuthManager…": "ذخیره کلید API در QgsAuthManager…",
    "Save AI settings": "ذخیره تنظیمات AI",
    "API keys use QgsAuthManager — never plain settings, projects, logs, or reports. "
    "Specification text may be confidential; consent is required before send.": (
        "کلیدهای API فقط در QgsAuthManager هستند — هرگز در تنظیمات ساده، پروژه، لاگ یا گزارش. "
        "متن مشخصات ممکن است محرمانه باشد؛ قبل از ارسال رضایت لازم است."
    ),
    "GeoDoctor cloud API (optional paid features)": "API ابری GeoDoctor (قابلیت‌های پولی اختیاری)",
    "API base URL": "آدرس پایه API",
    "Save API URL": "ذخیره آدرس API",
    "FILL_IN: after purchasing the domain and deploying the private server, "
    "set the HTTPS API base here. Tokens use QgsAuthManager.": (
        "FILL_IN: پس از خرید دامنه و استقرار سرور خصوصی، "
        "آدرس HTTPS API را اینجا بگذارید. توکن‌ها در QgsAuthManager می‌مانند."
    ),
    "Sign-in uses a one-time device code in your browser.": (
        "ورود با یک کد یک‌بارمصرف در مرورگر انجام می‌شود."
    ),
    "Not signed in. Offline free features need no account.": (
        "وارد نشده‌اید. قابلیت‌های رایگان آفلاین به حساب نیاز ندارند."
    ),
    "Credits balance: —": "مانده اعتبار: —",
    "Sign in with device code…": "ورود با کد دستگاه…",
    "Refresh balance": "بروزرسانی موجودی",
    "Sign out": "خروج",
    "FILL_IN: set API base URL in Settings to https://YOUR_DOMAIN/api/v1 "
    "after the domain is live. Production payment stays server-gated.": (
        "FILL_IN: پس از آماده شدن دامنه، آدرس API را در تنظیمات روی "
        "https://YOUR_DOMAIN/api/v1 بگذارید. پرداخت production سمت سرور قفل است."
    ),
    "Signed in as {email}": "وارد شده‌اید: {email}",
    "Credits balance: {n}": "مانده اعتبار: {n}",
    "User code: {code}\nOpen: {url}\nExpires in {sec}s": (
        "کد کاربر: {code}\nباز کنید: {url}\nانقضا: {sec} ثانیه"
    ),
    "Approve this code in the browser, then wait…": "کد را در مرورگر تأیید کنید و منتظر بمانید…",
    "Signed in.": "ورود انجام شد.",
    "AI endpoint settings saved (URL/model only; keys stay in Auth Manager).": (
        "تنظیمات AI ذخیره شد (فقط URL/مدل؛ کلیدها در Auth Manager می‌مانند)."
    ),
    "API base URL saved. Tokens stay in Auth Manager.": (
        "آدرس API ذخیره شد. توکن‌ها در Auth Manager می‌مانند."
    ),
    "API key (stored with QgsAuthManager, not in plain settings):": (
        "کلید API (ذخیره در QgsAuthManager، نه در تنظیمات ساده):"
    ),
    "Add default geometry rules for selected layers": "افزودن قواعد هندسی پیش‌فرض برای لایه‌های انتخاب‌شده",
    "<h3>GeoDoctor AI</h3>"
    "<p>Check spatial data against a client specification before delivery.</p>"
    "<p><b>Flow:</b> Data → Rules → Check → Fix → Report</p>"
    "<p>Works fully offline with manual rules. AI extraction and paid official reports are optional.</p>"
    "<p>Never modifies your source dataset. Fixes write to a new GeoPackage.</p>"
    "<p>Specification text may be confidential — consent is required before any network send.</p>": (
        "<h3>GeoDoctor AI</h3>"
        "<p>داده مکانی را قبل از تحویل در برابر مشخصات کارفرما بررسی کنید.</p>"
        "<p><b>مسیر:</b> داده ← قواعد ← بررسی ← اصلاح ← گزارش</p>"
        "<p>با قواعد دستی کاملاً آفلاین کار می‌کند. استخراج AI و گزارش رسمی اختیاری‌اند.</p>"
        "<p>داده منبع تغییر نمی‌کند. اصلاحات روی GeoPackage جدید نوشته می‌شوند.</p>"
        "<p>متن مشخصات ممکن است محرمانه باشد — قبل از هر ارسال شبکه رضایت لازم است.</p>"
    ),
    "Consent to send data": "رضایت برای ارسال داده",
    "Outbound payload preview": "پیش‌نمایش داده خروجی",
    "The following will leave this computer. Specification text may be confidential.\n"
    "No geometries, attribute values, or file paths are included. API keys are not shown.": (
        "موارد زیر از این رایانه خارج می‌شوند. متن مشخصات ممکن است محرمانه باشد.\n"
        "هندسه، مقادیر توصیفی یا مسیر فایل نیست. کلید API نمایش داده نمی‌شود."
    ),
    "Host: {h}": "میزبان: {h}",
    "Send": "ارسال",
    "Close": "بستن",
}
