# -*- coding: utf-8 -*-
"""Persian UI catalog (source English → fa). Whitelist-backed; no dynamic eval."""

from __future__ import annotations

# Keep keys identical to English source strings used with tr()/t().
FA: dict[str, str] = {
    # ----- chrome / global -----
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
    "Ready": "آماده",
    "Done": "انجام شد",
    "Stale — re-run this step": "قدیمی — این مرحله را دوباره اجرا کنید",
    "Blocked": "مسدود",
    "Current step": "مرحله فعلی",
    # ----- state banner roles -----
    "Empty": "خالی",
    "Loading": "در حال بارگذاری",
    "Error": "خطا",
    "Cancelled": "لغو شد",
    "Info": "اطلاعات",
    # ----- data step -----
    "1 · Data": "۱ · داده",
    "Select layers to profile and check.": "لایه‌ها را برای پروفایل و بررسی انتخاب کنید.",
    "Search layers…": "جستجوی لایه‌ها…",
    "Select all": "انتخاب همه",
    "Select none": "لغو انتخاب",
    "This project has no vector layers yet.": "این پروژه هنوز لایه برداری ندارد.",
    "Work domain template:": "الگوی حوزه کاری:",
    "Custom": "سفارشی",
    "Urban parcels": "قطعات شهری",
    "Land use": "کاربری زمین",
    "Roads": "معابر",
    "Water network": "شبکه آب",
    "Survey deliverable": "تحویل نقشه‌برداری",
    "Apply template rules": "اعمال قواعد قالب",
    "Load inactive template rules for the selected layers.": (
        "قواعد قالب غیرفعال را برای لایه‌های انتخاب‌شده بارگذاری کنید."
    ),
    "Profile of selected layers": "تحلیل لایه‌های انتخاب‌شده",
    "Layer": "لایه",
    "Geometry": "هندسه",
    "CRS": "سیستم مختصات",
    "Features": "عوارض",
    "Field": "فیلد",
    "Type": "نوع",
    "Nulls": "مقادیر خالی",
    "Distinct": "مقادیر منحصربه‌فرد",
    "No profile yet. Select layers, then continue.": (
        "هنوز پروفایلی نیست. لایه‌ها را انتخاب کنید، سپس ادامه دهید."
    ),
    "Profile & continue": "پروفایل و ادامه",
    "Profiling…": "در حال پروفایل…",
    "Profiling selected layers…": "پروفایل لایه‌های انتخاب‌شده…",
    "Profiling complete. Field null/distinct stats computed in memory.": (
        "پروفایل کامل شد. آمار فیلدها (خالی/منحصربه‌فرد) در حافظه محاسبه شد."
    ),
    # ----- rules step -----
    "2 · Rules": "۲ · قواعد",
    "Configure rules manually, or paste a specification for optional AI extraction.": (
        "قواعد را دستی تنظیم کنید، یا مشخصات را برای استخراج اختیاری با AI بچسبانید."
    ),
    "Manual rules (offline)": "قواعد دستی (آفلاین)",
    "Add rule": "افزودن قاعده",
    "Edit": "ویرایش",
    "Duplicate": "تکثیر",
    "Delete": "حذف",
    "Import…": "وارد کردن…",
    "Export…": "خروجی گرفتن…",
    "Extract from specification": "استخراج از مشخصات",
    "Paste structured specification text here (CRS, fields, topology, …).": (
        "متن مشخصات ساخت‌یافته را اینجا بچسبانید (CRS، فیلدها، توپولوژی، …)."
    ),
    "Show what would be sent": "پیش‌نمایش ارسال",
    "Extract rules with AI…": "استخراج قواعد با هوش مصنوعی…",
    "Activate selected rules": "فعال‌سازی قواعد انتخاب‌شده",
    "Active": "فعال",
    "Target": "هدف",
    "Parameters": "پارامترها",
    "Severity": "شدت",
    "Rule origin": "منشأ قاعده",
    "Source clause": "بند منبع",
    "Manual checks (from AI / unmatched clauses)": "بررسی‌های دستی (از AI / بندهای بدون تطبیق)",
    "Manual rules work offline. AI proposals stay inactive until you activate them. "
    "Configure your own AI endpoint in Settings.": (
        "قواعد دستی آفلاین کار می‌کنند. پیشنهادهای AI تا فعال‌سازی خاموش می‌مانند. "
        "اندپوینت AI خود را در تنظیمات تعریف کنید."
    ),
    "Continue to Check": "ادامه به بررسی",
    "Presets loaded. Inactive rules stay off until you enable them. "
    "Attribute presets need matching field names.": (
        "پیش‌فرض‌ها بارگذاری شدند. قواعد غیرفعال تا فعال‌سازی خاموش می‌مانند. "
        "پیش‌فرض‌های توصیفی به نام فیلد مطابق نیاز دارند."
    ),
    "Select a rule row first.": "ابتدا یک ردیف قاعده انتخاب کنید.",
    "Select AI-proposed rule rows first (then Activate).": (
        "ابتدا ردیف‌های قاعده پیشنهادی AI را انتخاب کنید (سپس فعال کنید)."
    ),
    "Activated {n} AI-proposed rules.": "فعال‌سازی {n} قاعده پیشنهادی AI.",
    "AI send cancelled — nothing left this computer.": (
        "ارسال AI لغو شد — چیزی از این رایانه خارج نشد."
    ),
    "Calling your AI provider…": "در حال تماس با ارائه‌دهنده AI…",
    "AI extraction failed: {e}": "استخراج AI با خطا مواجه شد: {e}",
    "AI proposed {n} inactive rules and {m} manual checks. "
    "Activate rules before Check.": (
        "AI پیشنهاد کرد {n} قاعده غیرفعال و {m} بررسی دستی. "
        "قبل از بررسی، قواعد را فعال کنید."
    ),
    "Imported {n} rules from {f}.": "{n} قاعده از {f} وارد شد.",
    "Exported {n} rules to {f}.": "{n} قاعده در {f} ذخیره شد.",
    "Import rule set": "وارد کردن مجموعه قواعد",
    "Export rule set": "خروجی مجموعه قواعد",
    "yes": "بله",
    "no": "خیر",
    # ----- check step -----
    "3 · Check": "۳ · بررسی",
    "Run deterministic checks and review findings.": (
        "بررسی‌های قطعی را اجرا کنید و یافته‌ها را مرور کنید."
    ),
    "Filter by rule, layer, or evidence…": "فیلتر بر اساس قاعده، لایه یا شواهد…",
    "All severities": "همه شدت‌ها",
    "Rule": "قاعده",
    "Feature": "عارضه",
    "Evidence": "شواهد",
    "Review status": "وضعیت بررسی",
    "Zoom to feature": "زوم به عارضه",
    "Summary: pass — | fail — | manual — | not checked —": (
        "خلاصه: قبول — | رد — | دستی — | بررسی‌نشده —"
    ),
    "Summary: pass {pass} | fail {fail} | manual {manual_check} | not checked {not_checked}": (
        "خلاصه: قبول {pass} | رد {fail} | دستی {manual_check} | بررسی‌نشده {not_checked}"
    ),
    "No findings yet. Run checks, then select a row for details.": (
        "هنوز یافته‌ای نیست. بررسی را اجرا کنید، سپس ردیفی برای جزئیات انتخاب کنید."
    ),
    "Run checks": "اجرای بررسی‌ها",
    "Checking…": "در حال بررسی…",
    "Running deterministic checks…": "در حال اجرای بررسی‌های قطعی…",
    "Checks finished. Double-click a finding to zoom.": (
        "بررسی‌ها تمام شدند. برای زوم روی یافته دوبارکلیک کنید."
    ),
    "No active rules. Use Data → Apply presets or Rules → Add rule first.": (
        "قاعده فعالی وجود ندارد. ابتدا از داده → اعمال پیش‌فرض‌ها یا قواعد → افزودن قاعده استفاده کنید."
    ),
    "Select a finding row first.": "ابتدا یک ردیف یافته انتخاب کنید.",
    "Task cancelled. Partial results were discarded.": (
        "وظیفه لغو شد. نتایج جزئی دور انداخته شدند."
    ),
    "Task cancelled.": "وظیفه لغو شد.",
    # ----- fix step -----
    "4 · Fix": "۴ · اصلاح",
    "Safe fixes write to a new GeoPackage only — never the source.": (
        "اصلاح امن فقط روی GeoPackage جدید نوشته می‌شود — هرگز روی منبع."
    ),
    "Preview Persian cleanup": "پیش‌نمایش پاکسازی فارسی",
    "Preview invalid geometry repair": "پیش‌نمایش اصلاح هندسه نامعتبر",
    "Selected: 0 / 0": "انتخاب‌شده: ۰ / ۰",
    "Selected: {n} / {t}": "انتخاب‌شده: {n} / {t}",
    "Preview (before → after)": "پیش‌نمایش (قبل → بعد)",
    "Use": "استفاده",
    "Old": "قدیم",
    "New": "جدید",
    "Output: (choose GeoPackage path)": "خروجی: (مسیر GeoPackage را انتخاب کنید)",
    "Output: {p}": "خروجی: {p}",
    "Browse…": "مرور…",
    "I confirm apply to a COPY only": "تأیید می‌کنم فقط روی یک کپی اعمال شود",
    "Change log": "گزارش تغییرات",
    "Timestamp": "زمان",
    "Preview fixes, confirm copy-only, then write a new GeoPackage.": (
        "اصلاحات را پیش‌نمایش کنید، کپی‌بودن را تأیید کنید، سپس GeoPackage جدید بنویسید."
    ),
    "Select rows, choose an output path, and confirm copy-only first.": (
        "ردیف‌ها را انتخاب کنید، مسیر خروجی را تعیین کنید و ابتدا کپی‌بودن را تأیید کنید."
    ),
    "Apply selected fixes": "اعمال اصلاحات انتخاب‌شده",
    "New GeoPackage for fixed copy": "GeoPackage جدید برای نسخه اصلاح‌شده",
    "Confirm that fixes will be applied to a COPY only.": (
        "تأیید کنید که اصلاحات فقط روی یک کپی اعمال می‌شوند."
    ),
    "Choose an output GeoPackage path first.": "ابتدا مسیر GeoPackage خروجی را انتخاب کنید.",
    "Output path is the same as a source layer. Choose a different output path.": (
        "مسیر خروجی با یکی از لایه‌های منبع یکسان است. مسیر دیگری انتخاب کنید."
    ),
    "Output file already exists. Overwrite?": "فایل خروجی از قبل وجود دارد. بازنویسی شود؟",
    "No fixes selected.": "هیچ اصلاحی انتخاب نشده است.",
    "Select the source vector layers in the Data step.": (
        "لایه‌های برداری منبع را در مرحله داده انتخاب کنید."
    ),
    "Wrote {n} changes to {p}. Source layer unchanged.": (
        "{n} تغییر در {p} نوشته شد. لایه منبع تغییر نکرد."
    ),
    "Fixed copy saved to:\n{p}\n\nAdd the fixed layer to the project?": (
        "نسخه اصلاح‌شده ذخیره شد در:\n{p}\n\nلایه اصلاح‌شده به پروژه اضافه شود؟"
    ),
    "Persian cleanup preview ready ({n} changes).": (
        "پیش‌نمایش پاکسازی فارسی آماده است ({n} تغییر)."
    ),
    "Invalid geometry repair preview ready ({n} geometries).": (
        "پیش‌نمایش اصلاح هندسه نامعتبر آماده است ({n} هندسه)."
    ),
    "Run checks first to find invalid geometries.": (
        "ابتدا بررسی‌ها را اجرا کنید تا هندسه‌های نامعتبر شناسایی شوند."
    ),
    # ----- report step -----
    "5 · Report": "۵ · گزارش",
    "Checks run on your computer. This report is not an official certification.": (
        "بررسی‌ها روی رایانه شما اجرا می‌شوند. این گزارش گواهی رسمی نیست."
    ),
    "Run checks to fill report metadata.": "بررسی‌ها را اجرا کنید تا متادیتای گزارش پر شود.",
    "Refresh from last check": "بروزرسانی از آخرین بررسی",
    "Export HTML": "خروجی HTML",
    "Export CSV": "خروجی CSV",
    "Official PDF/DOCX (coming soon)": "PDF/DOCX رسمی — به‌زودی",
    "Official sealed PDF/DOCX is not available in this version yet.": (
        "PDF/DOCX مهرشده رسمی در این نسخه هنوز در دسترس نیست."
    ),
    "Open saved file": "باز کردن فایل ذخیره‌شده",
    "Requirement": "الزام",
    "Status": "وضعیت",
    "Run checks first, then export free HTML/CSV.": (
        "ابتدا بررسی را اجرا کنید، سپس HTML/CSV رایگان بگیرید."
    ),
    "Export HTML report": "خروجی گزارش HTML",
    "Export CSV report": "خروجی گزارش CSV",
    "Report ready. Score={score}. Not an official certification.": (
        "گزارش آماده است. امتیاز={score}. این گواهی رسمی نیست."
    ),
    "Saved:\n{p}": "ذخیره شد:\n{p}",
    "No exported file found.": "فایل خروجی یافت نشد.",
    "Dataset": "مجموعه داده",
    "Plugin": "افزونه",
    "Run checks before exporting a report.": "قبل از خروجی گزارش، بررسی‌ها را اجرا کنید.",
    # ----- settings page -----
    "Language and display": "زبان و نمایش",
    "Interface language": "زبان رابط",
    "Persian (فارسی)": "فارسی",
    "Apply language": "اعمال زبان",
    "فارسی": "فارسی",
    "English": "English",
    "Your AI provider": "ارائه‌دهنده AI شما",
    "Base URL": "آدرس پایه",
    "Model": "مدل",
    "Model name (required for remote APIs)": "نام مدل (برای APIهای راه دور اجباری است)",
    "Store API key securely…": "ذخیره امن کلید API",
    "Save AI settings": "ذخیره تنظیمات AI",
    "Optional key is stored securely by QGIS — never in plain settings, projects, logs, or reports. "
    "Local OpenAI-compatible servers may work without a key. "
    "Specification text may be confidential; consent is required before send.": (
        "کلید اختیاری به‌صورت امن توسط QGIS ذخیره می‌شود — هرگز در تنظیمات ساده، پروژه، لاگ یا گزارش. "
        "سرورهای محلی سازگار با OpenAI ممکن است بدون کلید کار کنند. "
        "متن مشخصات ممکن است محرمانه باشد؛ قبل از ارسال رضایت لازم است."
    ),
    "Privacy and consent": "حریم خصوصی و رضایت",
    "Nothing is sent to a network endpoint until you review the payload and allow it once. "
    "Changing the AI host requires a new consent.": (
        "تا زمانی که داده را مرور نکرده و یک‌بار اجازه ندهید، چیزی به اندپوینت شبکه ارسال نمی‌شود. "
        "تغییر میزبان AI نیاز به رضایت جدید دارد."
    ),
    "Developer — cloud API override": "توسعه‌دهنده — بازنویسی API ابری",
    "API base URL": "آدرس پایه API",
    "Save API URL": "ذخیره آدرس API",
    "Developer mode only. Must be HTTPS. Tokens stay bound to this origin.": (
        "فقط در حالت توسعه‌دهنده. باید HTTPS باشد. توکن‌ها به این origin متصل می‌مانند."
    ),
    "About": "درباره",
    "GeoDoctor AI — free offline core. Cloud account features activate when the service is online.": (
        "GeoDoctor AI — هسته آفلاین رایگان. قابلیت‌های حساب ابری هنگام آنلاین بودن سرویس فعال می‌شوند."
    ),
    "API base URL saved. Tokens stay in Auth Manager.": (
        "آدرس API ذخیره شد. توکن‌ها در Auth Manager می‌مانند."
    ),
    "AI endpoint settings saved (URL/model only; keys stay in Auth Manager).": (
        "تنظیمات اندپوینت AI ذخیره شد (فقط URL/مدل؛ کلیدها در Auth Manager می‌مانند)."
    ),
    # ----- store key dialog -----
    "Store API key": "ذخیره کلید API",
    "API key (stored securely by QGIS, not in plain settings):": (
        "کلید API (ذخیره امن توسط QGIS، نه در تنظیمات ساده):"
    ),
    "API key stored securely.": "کلید API به‌صورت امن ذخیره شد.",
    # ----- account page -----
    "Sign-in uses a one-time device code in your browser.": (
        "ورود با یک کد یک‌بارمصرف در مرورگر انجام می‌شود."
    ),
    "Not signed in. Offline free features need no account.": (
        "وارد نشده‌اید. قابلیت‌های رایگان آفلاین به حساب نیاز ندارند."
    ),
    "Credits balance: —": "مانده اعتبار: —",
    "Sign in": "ورود",
    "Refresh balance": "بروزرسانی موجودی",
    "Buy credits": "خرید اعتبار",
    "Sign out": "خروج",
    "Copy code": "کپی کد",
    "Open browser": "باز کردن مرورگر",
    "Cloud account services are not available yet.": (
        "سرویس‌های حساب ابری هنوز در دسترس نیستند."
    ),
    "API URL is not configured.": "آدرس API پیکربندی نشده است.",
    "Signed in as {email}": "وارد شده‌اید: {email}",
    "Credits balance: {n}": "مانده اعتبار: {n}",
    "User code: {code}\nOpen: {url}\nExpires in {sec}s": (
        "کد کاربر: {code}\nباز کنید: {url}\nانقضا: {sec} ثانیه"
    ),
    "Approve this code in the browser, then wait…": "کد را در مرورگر تأیید کنید و منتظر بمانید…",
    "Signed in.": "ورود انجام شد.",
    # ----- consent dialog -----
    "Consent to send data": "رضایت برای ارسال داده",
    "Outbound payload preview": "پیش‌نمایش داده خروجی",
    "The following will leave this computer. "
    "Specification text may be confidential.\n"
    "No geometries, attribute values, or file paths are included. "
    "API keys are not shown.": (
        "موارد زیر از این رایانه خارج می‌شوند. متن مشخصات ممکن است محرمانه باشد.\n"
        "هندسه، مقادیر توصیفی یا مسیر فایل نیست. کلید API نمایش داده نمی‌شود."
    ),
    "Host: {h}": "میزبان: {h}",
    "Allow once": "یک‌بار اجازه دهید",
    "Close": "بستن",
    "(configure Base URL in Settings)": "(آدرس پایه را در تنظیمات پیکربندی کنید)",
    # ----- rule editor dialog -----
    "Edit rule": "ویرایش قاعده",
    "Id": "شناسه",
    "Parameters (JSON)": "پارامترها (JSON)",
    "Rule id is required.": "شناسه قاعده الزامی است.",
    "Parameters must be valid JSON: {e}": "پارامترها باید JSON معتبر باشند: {e}",
    "Parameters JSON must be an object.": "JSON پارامترها باید یک شیء باشد.",
    # ----- misc / helpers -----
    "Select one or more vector layers in the Data step.": (
        "یک یا چند لایه برداری را در مرحله داده انتخاب کنید."
    ),
    "Select vector layers first.": "ابتدا لایه‌های برداری را انتخاب کنید.",
    "Paste a specification first.": "ابتدا مشخصات را بچسبانید.",
    "Set AI Base URL in Settings first.": "ابتدا آدرس پایه AI را در تنظیمات تنظیم کنید.",
    # ----- help page -----
    "<h3>GeoDoctor AI</h3>"
    "<p>Check spatial data against a client specification before delivery.</p>"
    "<p><b>Quick start</b></p>"
    "<ol>"
    "<li><b>Data</b> — select layers and profile them.</li>"
    "<li><b>Rules</b> — add manual rules or extract from a specification with your AI.</li>"
    "<li><b>Check</b> — run deterministic checks and review findings.</li>"
    "<li><b>Fix</b> — preview safe fixes and write a new GeoPackage.</li>"
    "<li><b>Report</b> — export free HTML/CSV (not an official certification).</li>"
    "</ol>"
    "<p>Works fully offline with manual rules. A sample GeoPackage is bundled under sample_data.</p>"
    "<p>Privacy: consent is required before any network send. Support and issues: project homepage.</p>": (
        "<h3>GeoDoctor AI</h3>"
        "<p>داده مکانی را قبل از تحویل در برابر مشخصات کارفرما بررسی کنید.</p>"
        "<p><b>شروع سریع</b></p>"
        "<ol>"
        "<li><b>داده</b> — لایه‌ها را انتخاب کنید و پروفایل بگیرید.</li>"
        "<li><b>قواعد</b> — قواعد دستی اضافه کنید یا با AI از مشخصات استخراج کنید.</li>"
        "<li><b>بررسی</b> — بررسی‌های قطعی را اجرا کنید و یافته‌ها را مرور کنید.</li>"
        "<li><b>اصلاح</b> — اصلاحات امن را پیش‌نمایش کنید و GeoPackage جدید بنویسید.</li>"
        "<li><b>گزارش</b> — HTML/CSV رایگان خروجی بگیرید (گواهی رسمی نیست).</li>"
        "</ol>"
        "<p>با قواعد دستی کاملاً آفلاین کار می‌کند. یک GeoPackage نمونه در sample_data موجود است.</p>"
        "<p>حریم خصوصی: قبل از هر ارسال شبکه رضایت لازم است. پشتیبانی: صفحه اصلی پروژه.</p>"
    ),
}
