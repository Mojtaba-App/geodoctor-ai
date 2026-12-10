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
    "Complete the previous step first.": "لطفاً ابتدا مرحله قبل را تمام کنید.",
    "Complete Data first: select layers and run Profile & continue.": (
        "ابتدا مرحله داده را تمام کنید: لایه را انتخاب کنید و «پروفایل و ادامه» را بزنید."
    ),
    "Complete Rules first: enable at least one active rule.": (
        "ابتدا مرحله قواعد را تمام کنید: حداقل یک قاعده را فعال کنید."
    ),
    "Complete Check first: run checks successfully.": (
        "ابتدا مرحله بررسی را تمام کنید: چک‌ها را با موفقیت اجرا کنید."
    ),
    "Complete Fix first: apply selected fixes or continue without fixes.": (
        "ابتدا مرحله اصلاح را تمام کنید: اصلاحات را اعمال کنید یا بدون اصلاح ادامه دهید."
    ),
    "Enable at least one active rule before continuing to Check.": (
        "برای رفتن به بررسی، حداقل یک قاعده فعال لازم است."
    ),
    "Complete Data and Rules before running checks.": (
        "قبل از اجرای بررسی، مراحل داده و قواعد را کامل کنید."
    ),
    "No fixes selected. Continue to Report without writing a GeoPackage copy?": (
        "اصلاحی انتخاب نشده است. بدون ذخیره کپی GeoPackage به گزارش بروید؟"
    ),
    "Apply fixes / continue": "اعمال اصلاح / ادامه",
    "Requires at least one active rule and a completed Data profile.": (
        "دست‌کم یک قاعده فعال و پروفایل دادهٔ کامل لازم است."
    ),
    "Apply selected fixes, or continue to Report with none selected.": (
        "اصلاحات انتخاب‌شده را اعمال کنید، یا بدون انتخاب به گزارش ادامه دهید."
    ),
    # ----- state banner roles -----
    "Empty": "خالی",
    "Loading": "در حال بارگذاری",
    "Error": "خطا",
    "Cancelled": "لغو شد",
    "Info": "اطلاعات",
    # ----- data step -----
    "1 · Data": "۱ · داده",
    "Select layers to profile and check.": "لایه‌ها را برای پروفایل و بررسی انتخاب کنید.",
    "Choose vector layers, then profile them before checks.": (
        "لایه‌های برداری را انتخاب کنید، سپس قبل از بررسی پروفایل بگیرید."
    ),
    "Search layers…": "جستجوی لایه‌ها…",
    "Select all": "انتخاب همه",
    "Select none": "لغو انتخاب",
    "This project has no vector layers yet.": "در این پروژه هنوز لایه برداری نیست.",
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
    "Add offline rules yourself, or optionally extract from a specification with your AI.": (
        "قواعد آفلاین را خودتان اضافه کنید، یا در صورت نیاز با AI از مشخصات استخراج کنید."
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
    "Manual rules work offline. AI suggestions stay off until you activate them. "
    "Set your own AI endpoint in Settings — nothing is sent without consent.": (
        "قواعد دستی آفلاین کار می‌کنند. پیشنهادهای AI تا وقتی فعال نکنید خاموش می‌مانند. "
        "اندپوینت AI را در تنظیمات بگذارید — بدون رضایت شما چیزی ارسال نمی‌شود."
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
    "Run local checks on your machine, then review each finding.": (
        "بررسی‌ها را روی همین رایانه اجرا کنید، سپس هر یافته را مرور کنید."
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
    "No findings yet. Run checks, then click a row to see details.": (
        "هنوز یافته‌ای نیست. بررسی را اجرا کنید، بعد روی یک ردیف کلیک کنید تا جزئیات دیده شود."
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
    "Fixes are written only to a new GeoPackage — your source layers stay untouched.": (
        "اصلاحات فقط در GeoPackage جدید نوشته می‌شوند — لایه‌های منبع دست‌نخورده می‌مانند."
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
    "Preview changes, confirm copy-only, then save a new GeoPackage.": (
        "تغییرات را پیش‌نمایش کنید، تأیید کنید فقط روی کپی است، سپس GeoPackage جدید ذخیره کنید."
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
    "Checks stay on your computer. Free HTML/CSV is a working report — not an official seal.": (
        "بررسی‌ها روی رایانه شما می‌مانند. HTML/CSV رایگان گزارش کاری است — مهر رسمی نیست."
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
    "Run checks first, then export free HTML or CSV.": (
        "ابتدا بررسی را اجرا کنید، سپس HTML یا CSV رایگان بگیرید."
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
    "Test connection": "تست اتصال",
    "Save AI settings": "ذخیره تنظیمات AI",
    "Set AI model name in Settings first.": "ابتدا نام مدل را در تنظیمات وارد کنید.",
    "Set AI Base URL in Settings first.": "ابتدا آدرس پایه AI را در تنظیمات وارد کنید.",
    "Could not store API key securely: {e}": "ذخیره کلید ممکن نشد: {e}",
    "AI connection test failed: {e}": "تست اتصال ناموفق: {e}",
    "Connection test OK.\n{detail}": "اتصال موفق.\n{detail}",
    "This host needs an API key. Store it securely, then retest.": (
        "این میزبان به کلید API نیاز دارد. کلید را امن ذخیره کنید، بعد دوباره تست کنید."
    ),
    "Saved key reference was invalid. Store the API key again, then retest.": (
        "ارجاع کلید قبلی نامعتبر بود. دوباره کلید را ذخیره کنید، بعد تست کنید."
    ),
    "Host rejected the key. Store a valid API key, then retest.": (
        "میزبان کلید را نپذیرفت. کلید معتبر ذخیره کنید، بعد دوباره تست کنید."
    ),
    "The server answered, but rejected this API key. "
    "Copy it again from the provider and store it.": (
        "سرور جواب داد، اما این کلید را نپذیرفت. کلید را دوباره از سرویس کپی کنید و ذخیره کنید."
    ),
    "This key is only kept for the current QGIS session. "
    "Unlock Authentication and save it again if you want it next time.": (
        "این کلید فقط تا وقتی QGIS باز است می‌ماند. برای دفعه بعد، Authentication را باز کنید و دوباره ذخیره کنید."
    ),
    "The server did not answer in time. Check the address, then try again.": (
        "سرور به‌موقع جواب نداد. آدرس را بررسی کنید و دوباره تلاش کنید."
    ),
    "Testing connection…": "در حال تست اتصال…",
    "Preparing preview…": "در حال آماده‌سازی پیش‌نمایش…",
    "Preparing preview of {layer}…": "در حال پیش‌نمایش {layer}…",
    "Reading layers…": "در حال خواندن لایه‌ها…",
    "Reading {layer}…": "در حال خواندن {layer}…",
    "Writing the fixed copy…": "در حال نوشتن نسخه اصلاح‌شده…",
    "Writing {layer}…": "در حال نوشتن {layer}…",
    "This host requires an API key. "
    "Click «Store API key securely…», then retry Test connection.": (
        "این میزبان به کلید API نیاز دارد. کلید را امن ذخیره کنید، سپس تست را تکرار کنید."
    ),
    "Stored API key reference was outdated and was cleared. "
    "Click «Store API key securely…», paste the key, then retry Test connection.": (
        "ارجاع کلید منقضی بود و پاک شد. دوباره کلید را ذخیره کنید، سپس تست کنید."
    ),
    "Host requires authentication. "
    "Store a valid API key securely, then retry Test connection.": (
        "میزبان احراز هویت می‌خواهد. کلید معتبر ذخیره کنید، سپس تست کنید."
    ),
    "No API key is stored (OK for many local servers).": (
        "کلید ذخیره نشده (برای بسیاری از سرورهای محلی اشکالی ندارد)."
    ),
    "Keys stay in QGIS Authentication (not plain settings/logs). "
    "Localhost often needs no key. Test connection before extract; send only after consent.": (
        "کلید در Authentication کیو‌جی‌آی‌اس می‌ماند (نه تنظیمات ساده/لاگ). "
        "localhost معمولاً بدون کلید است. قبل از استخراج تست کنید؛ ارسال فقط با رضایت."
    ),
    "API keys are stored by QGIS Authentication — never in plain settings, projects, logs, or reports. "
    "Local OpenAI-compatible servers often need no key. "
    "Use Test connection before extract. Specification text leaves this PC only after you consent.": (
        "کلید در Authentication می‌ماند — نه تنظیمات ساده/لاگ/گزارش. "
        "localhost اغلب بدون کلید است. قبل از استخراج تست کنید؛ ارسال فقط با رضایت."
    ),
    "Privacy and consent": "حریم خصوصی و رضایت",
    "Nothing is sent until you review and allow once. Changing the AI host needs new consent.": (
        "تا مرور و اجازه یک‌باره، چیزی ارسال نمی‌شود. تغییر میزبان AI رضایت جدید می‌خواهد."
    ),
    "Nothing is sent over the network until you review the payload and allow it once. "
    "If you change the AI host, you must consent again.": (
        "تا مرور و اجازه یک‌باره، چیزی ارسال نمی‌شود. تغییر میزبان رضایت جدید می‌خواهد."
    ),
    "Developer — cloud API override": "توسعه‌دهنده — بازنویسی API ابری",
    "Developer — cloud API": "توسعه‌دهنده — API ابری",
    "Enable local / developer cloud API": "فعال‌سازی API ابری لوکال / توسعه‌دهنده",
    "Turn this on to connect Account to your local web server "
    "(http://127.0.0.1:8765). Off for normal users until the cloud service is live.": (
        "برای اتصال بخش حساب به وب سرور لوکال روشن کنید "
        "(http://127.0.0.1:8765). برای کاربران عادی تا آنلاین شدن سرویس خاموش بماند."
    ),
    "API base URL": "آدرس پایه API",
    "Save API URL": "ذخیره آدرس API",
    "Developer mode only. Must be HTTPS. Tokens stay bound to this origin.": (
        "فقط حالت توسعه‌دهنده. باید HTTPS باشد. توکن‌ها به همین آدرس پایه متصل می‌مانند."
    ),
    "Developer mode only. Use HTTPS in production, or http://127.0.0.1 "
    "for local web. Tokens stay bound to this origin.": (
        "فقط حالت توسعه‌دهنده. در تولید HTTPS؛ برای وب لوکال http://127.0.0.1. "
        "توکن‌ها به همین origin متصل می‌مانند."
    ),
    "Default local URL is used if empty. Production must be HTTPS. "
    "Tokens stay bound to this origin.": (
        "اگر خالی باشد آدرس لوکال پیش‌فرض است. در تولید باید HTTPS باشد. "
        "توکن‌ها به همین origin متصل می‌مانند."
    ),
    "Developer mode is required to override the cloud API URL.": (
        "برای تغییر آدرس API ابری باید حالت توسعه‌دهنده فعال باشد."
    ),
    "Local cloud API enabled. Account sign-in can use the local web server.": (
        "API ابری لوکال فعال شد. ورود حساب می‌تواند از وب سرور لوکال استفاده کند."
    ),
    "Device verification URL is missing or unsafe.": (
        "آدرس تأیید دستگاه وجود ندارد یا ناامن است."
    ),
    "The account server sent a redirect; request blocked for safety.": (
        "سرور حساب درخواست را به آدرس دیگری هدایت کرد؛ برای امنیت، درخواست مسدود شد."
    ),
    "Signed in to a different server. Sign out and sign in again.": (
        "ورود قبلی برای سرور دیگری بوده است. خارج شوید و دوباره وارد شوید."
    ),
    "Device code expired": "کد دستگاه منقضی شد",
    "Empty token": "توکن خالی",
    "About": "درباره",
    "GeoDoctor AI — free offline core. Cloud account features activate when the service is online.": (
        "GeoDoctor AI — هسته آفلاین رایگان. قابلیت‌های حساب ابری هنگام آنلاین بودن سرویس فعال می‌شوند."
    ),
    "GeoDoctor AI — free offline checks and fixes. Cloud account features appear when the service is online.": (
        "GeoDoctor AI — بررسی و اصلاح آفلاین رایگان. قابلیت‌های حساب ابری وقتی سرویس آنلاین باشد دیده می‌شوند."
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
    "API key (saved by QGIS Authentication, not in plain settings):": (
        "کلید API (در Authentication کیو‌جی‌آی‌اس، نه تنظیمات ساده):"
    ),
    "API key (saved by QGIS Authentication, not in plain settings):\n\n"
    "Tip: Permanent save → QGIS menu Settings → Options → Authentication "
    "(unlock if asked) → then store the key here again.": (
        "کلید API (در Authentication کیو‌جی‌آی‌اس، نه تنظیمات ساده):\n\n"
        "راهنما: ذخیره دائمی → منوی Settings کیو‌جی‌آی‌اس ← Options ← Authentication "
        "(در صورت نیاز قفل را باز کنید) ← سپس دوباره کلید را اینجا ذخیره کنید."
    ),
    "Tip: Permanent save → QGIS menu Settings → Options → Authentication "
    "(unlock if asked) → then store the key here again.": (
        "راهنما: ذخیره دائمی → Settings ← Options ← Authentication "
        "(در صورت نیاز قفل را باز کنید) ← سپس دوباره کلید را اینجا ذخیره کنید."
    ),
    "Tip: save URL/model, store key if needed, then test.": (
        "راهنما: URL و مدل را ذخیره کنید؛ در صورت نیاز کلید بگذارید؛ بعد تست کنید."
    ),
    "Connection successful.": "اتصال موفق.",
    "HTTP {status}": "HTTP {status}",
    "Models available: {n}.": "تعداد مدل‌های در دسترس: {n}.",
    "Model '{model}' was not listed. Examples: {preview}": (
        "مدل «{model}» در فهرست نبود. نمونه: {preview}"
    ),
    "Provider answered /models successfully.": "پاسخ /models با موفقیت دریافت شد.",
    "Chat probe accepted model '{model}'.": "آزمایش chat مدل «{model}» را پذیرفت.",
    "Provider responded successfully.": "ارائه‌دهنده با موفقیت پاسخ داد.",
    "Tip · Data: select vector layers, then Profile & continue.": (
        "راهنما · داده: لایه‌های برداری را انتخاب کنید، سپس «پروفایل و ادامه»."
    ),
    "Tip · Rules: enable at least one active rule (manual or AI).": (
        "راهنما · قواعد: حداقل یک قاعده فعال کنید (دستی یا AI)."
    ),
    "Tip · Check: run local checks, then review findings.": (
        "راهنما · بررسی: چک محلی را اجرا کنید، سپس یافته‌ها را مرور کنید."
    ),
    "Tip · Fix: preview changes; write only to a new GeoPackage copy.": (
        "راهنما · اصلاح: تغییرات را پیش‌نمایش کنید؛ فقط روی کپی GeoPackage بنویسید."
    ),
    "Tip · Report: export free HTML/CSV — not an official seal.": (
        "راهنما · گزارش: HTML/CSV رایگان بگیرید — مهر رسمی نیست."
    ),
    "API key stored securely.": "کلید ذخیره شد.",
    "API key stored securely. You can run Test connection now.": (
        "کلید ذخیره شد. می‌توانید تست اتصال را بزنید."
    ),
    "API key saved. You can run Test connection.": (
        "کلید ذخیره شد. می‌توانید تست اتصال را بزنید."
    ),
    "API key kept for this QGIS session only (Auth Manager could not "
    "persist it). You can run Test connection now. For permanent storage, "
    "unlock Settings → Options → Authentication and store the key again.": (
        "کلید فقط تا بستن QGIS نگه داشته شد. برای ذخیره دائمی: "
        "Options → Authentication را باز کنید و دوباره ذخیره کنید."
    ),
    "Key works only until QGIS closes. "
    "For permanent save: unlock Options → Authentication, then store again.": (
        "کلید فقط تا بستن QGIS کار می‌کند. "
        "برای ذخیره دائمی: Options → Authentication را باز کنید و دوباره ذخیره کنید."
    ),
    "Paste your API key first (empty key only for localhost).": (
        "ابتدا کلید API را وارد کنید (کلید خالی فقط برای localhost)."
    ),
    "Empty API key is only allowed for localhost providers. "
    "Paste your API key, then store it.": (
        "کلید خالی فقط برای سرور محلی مجاز است. کلید را وارد و ذخیره کنید."
    ),
    "Key was not saved. Unlock QGIS → Options → Authentication, then store again.": (
        "کلید ذخیره نشد. Options → Authentication را باز کنید و دوباره ذخیره کنید."
    ),
    "Key save did not stick. Unlock QGIS Authentication "
    "(Settings → Options → Authentication), then store the key again.": (
        "ذخیره کلید ماندگار نشد. Options → Authentication را باز کنید و دوباره ذخیره کنید."
    ),
    # ----- account page -----
    "Sign-in uses a one-time device code in your browser.": (
        "ورود با یک کد یک‌بارمصرف در مرورگر انجام می‌شود."
    ),
    "Sign in with a one-time code in your browser — the plugin never asks for your password.": (
        "با یک کد یک‌بارمصرف در مرورگر وارد شوید — افزونه هرگز رمز عبور نمی‌پرسد."
    ),
    "Cloud sign-in uses a one-time browser code. "
    "The plugin never asks for your password.": (
        "ورود ابری با یک کد یک‌بارمصرف در مرورگر است. افزونه هرگز رمز عبور نمی‌پرسد."
    ),
    "1) Start sign-in here  ·  2) Confirm the code on the website  ·  "
    "3) This panel updates automatically": (
        "۱) اینجا ورود را شروع کنید  ·  ۲) کد را در وب‌سایت تأیید کنید  ·  "
        "۳) این پنل خودش به‌روز می‌شود"
    ),
    "Your password stays in the browser. Tokens are stored in QGIS Authentication.": (
        "رمز فقط در مرورگر می‌ماند. توکن در Authentication کیو‌جی‌آی‌اس ذخیره می‌شود."
    ),
    "Not signed in. Offline free features need no account.": (
        "وارد نشده‌اید. قابلیت‌های رایگان آفلاین به حساب نیاز ندارند."
    ),
    "Not signed in. Free offline features work without an account.": (
        "وارد نشده‌اید. قابلیت‌های رایگان آفلاین بدون حساب کار می‌کنند."
    ),
    "Credits balance: —": "موجودی اعتبار: —",
    "Account credits: —": "موجودی اعتبار: —",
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
    "Enable local / developer cloud API in Settings, or wait for the public service.": (
        "در تنظیمات API لوکال/توسعه‌دهنده را فعال کنید، یا منتظر سرویس عمومی بمانید."
    ),
    "Signed in as {email}": "وارد شده‌اید: {email}",
    "Credits balance: {n}": "موجودی اعتبار: {n}",
    "Account credits: {n}": "موجودی اعتبار: {n}",
    "User code: {code}\nOpen: {url}\nExpires in {sec}s": (
        "کد کاربر: {code}\nباز کنید: {url}\nانقضا: {sec} ثانیه"
    ),
    "One-time sign-in code": "کد یک‌بارمصرف ورود",
    "Open in browser: {url}": "در مرورگر باز کنید: {url}",
    "Code valid for {clock} ({sec}s)": "اعتبار کد: {clock} ({sec} ثانیه)",
    "Keep this panel open. After browser approval, access appears here.": (
        "این پنل را باز بگذارید. پس از تأیید در مرورگر، دسترسی اینجا ظاهر می‌شود."
    ),
    "Waiting for browser approval… Keep this panel open.": (
        "در انتظار تأیید مرورگر… این پنل را باز بگذارید."
    ),
    "Approve this code in the browser, then wait…": "کد را در مرورگر تأیید کنید و منتظر بمانید…",
    "This sign-in code expired (~10 min). Start sign-in again.": (
        "کد ورود منقضی شد (حدود ۱۰ دقیقه). دوباره ورود را شروع کنید."
    ),
    "This sign-in code was already used. Start again.": (
        "این کد قبلاً استفاده شده. دوباره شروع کنید."
    ),
    "Unknown sign-in code. Start sign-in again.": (
        "کد ورود ناشناخته است. دوباره ورود را شروع کنید."
    ),
    "Too many attempts. Wait a moment and try again.": (
        "تلاش‌های زیاد. کمی صبر کنید و دوباره امتحان کنید."
    ),
    "Cannot reach the account server. Check the local web server.": (
        "به سرور حساب دسترسی نیست. وب سرور لوکال را بررسی کنید."
    ),
    "Sign-in failed: empty token from server.": "ورود ناموفق: توکن خالی از سرور.",
    "Sign-in cancelled.": "ورود لغو شد.",
    "Account request failed.": "درخواست حساب ناموفق بود.",
    "Device code expired": "کد دستگاه منقضی شد",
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
    "<h3>GeoDoctor AI</h3>"
    "<p>Check spatial data against a client specification before you deliver.</p>"
    "<p><b>Quick start</b></p>"
    "<ol>"
    "<li><b>Data</b> — select layers and profile them.</li>"
    "<li><b>Rules</b> — add offline rules, or optionally extract from a specification with your AI.</li>"
    "<li><b>Check</b> — run local checks and review findings.</li>"
    "<li><b>Fix</b> — preview safe fixes and write a new GeoPackage copy.</li>"
    "<li><b>Report</b> — export free HTML/CSV (not an official certification).</li>"
    "</ol>"
    "<p>Manual rules work fully offline. A sample GeoPackage is under sample_data.</p>"
    "<p>Privacy: nothing is sent until you consent. Keys stay in QGIS Authentication. Support: project homepage.</p>": (
        "<h3>GeoDoctor AI</h3>"
        "<p>داده مکانی را قبل از تحویل، در برابر مشخصات کارفرما بررسی کنید.</p>"
        "<p><b>شروع سریع</b></p>"
        "<ol>"
        "<li><b>داده</b> — لایه‌ها را انتخاب کنید و پروفایل بگیرید.</li>"
        "<li><b>قواعد</b> — قواعد آفلاین اضافه کنید، یا در صورت نیاز با AI از مشخصات استخراج کنید.</li>"
        "<li><b>بررسی</b> — بررسی محلی را اجرا کنید و یافته‌ها را مرور کنید.</li>"
        "<li><b>اصلاح</b> — اصلاح امن را پیش‌نمایش کنید و کپی GeoPackage جدید بنویسید.</li>"
        "<li><b>گزارش</b> — HTML/CSV رایگان بگیرید (گواهی رسمی نیست).</li>"
        "</ol>"
        "<p>با قواعد دستی کاملاً آفلاین کار می‌کند. نمونه GeoPackage در sample_data است.</p>"
        "<p>حریم خصوصی: تا رضایت ندهید چیزی ارسال نمی‌شود. کلیدها در Authentication کیو‌جی‌آی‌اس می‌مانند. پشتیبانی: صفحه اصلی پروژه.</p>"
    ),
    "<h3>GeoDoctor AI — Help</h3>"
    "<p>Check spatial data against a client specification before you deliver. "
    "The free core runs on your computer.</p>"
    "<h4>Quick start</h4>"
    "<ol>"
    "<li><b>Data</b> — select vector layers and run Profile &amp; continue.</li>"
    "<li><b>Rules</b> — add offline rules, or optionally extract from a specification with your AI.</li>"
    "<li><b>Check</b> — run local checks and review each finding.</li>"
    "<li><b>Fix</b> — preview safe fixes; write only a new GeoPackage copy.</li>"
    "<li><b>Report</b> — export free HTML/CSV (working report, not an official seal).</li>"
    "</ol>"
    "<h4>AI (optional)</h4>"
    "<ul>"
    "<li>Set Base URL and Model in Settings.</li>"
    "<li>Remote hosts need an API key stored in QGIS Authentication.</li>"
    "<li>Permanent key path: Settings → Options → Authentication (unlock) → Store API key.</li>"
    "<li>Use Test connection before extract. Specification text is sent only after consent.</li>"
    "</ul>"
    "<h4>Privacy &amp; safety</h4>"
    "<ul>"
    "<li>Nothing leaves this PC until you review the payload and allow once.</li>"
    "<li>Keys are never stored in plain project settings, logs, or reports.</li>"
    "<li>Fixes never overwrite source layers — only a new GeoPackage.</li>"
    "</ul>"
    "<h4>Account (optional)</h4>"
    "<p>Sign-in uses a one-time browser code. The plugin never asks for your website password. "
    "Offline features work without an account.</p>"
    "<p>Sample data: <code>sample_data</code> in the plugin folder. Support: project homepage.</p>": (
        "<h3>GeoDoctor AI — راهنما</h3>"
        "<p>داده مکانی را قبل از تحویل با مشخصات کارفرما بسنجید. هسته رایگان روی رایانه شما اجرا می‌شود.</p>"
        "<h4>شروع سریع</h4>"
        "<ol>"
        "<li><b>داده</b> — لایه‌های برداری را انتخاب و «پروفایل و ادامه» را بزنید.</li>"
        "<li><b>قواعد</b> — قواعد آفلاین اضافه کنید، یا در صورت نیاز با AI از مشخصات استخراج کنید.</li>"
        "<li><b>بررسی</b> — چک محلی را اجرا کنید و هر یافته را مرور کنید.</li>"
        "<li><b>اصلاح</b> — اصلاح امن را پیش‌نمایش کنید؛ فقط کپی GeoPackage جدید بنویسید.</li>"
        "<li><b>گزارش</b> — HTML/CSV رایگان بگیرید (گزارش کاری؛ مهر رسمی نیست).</li>"
        "</ol>"
        "<h4>هوش مصنوعی (اختیاری)</h4>"
        "<ul>"
        "<li>آدرس پایه و مدل را در تنظیمات وارد کنید.</li>"
        "<li>میزبان راه دور به کلید API در Authentication کیو‌جی‌آی‌اس نیاز دارد.</li>"
        "<li>مسیر ذخیره دائمی: Settings ← Options ← Authentication (باز کردن قفل) ← ذخیره کلید.</li>"
        "<li>قبل از استخراج «تست اتصال» را بزنید. متن مشخصات فقط بعد از رضایت ارسال می‌شود.</li>"
        "</ul>"
        "<h4>حریم خصوصی و ایمنی</h4>"
        "<ul>"
        "<li>تا مرور محتوا و اجازه یک‌باره، چیزی از این رایانه خارج نمی‌شود.</li>"
        "<li>کلید در تنظیمات ساده پروژه، لاگ یا گزارش ذخیره نمی‌شود.</li>"
        "<li>اصلاحات لایه منبع را بازنویسی نمی‌کنند — فقط GeoPackage جدید.</li>"
        "</ul>"
        "<h4>حساب (اختیاری)</h4>"
        "<p>ورود با کد یک‌بارمصرف مرورگر است. افزونه رمز وب‌سایت را نمی‌پرسد. "
        "قابلیت‌های آفلاین بدون حساب کار می‌کنند.</p>"
        "<p>داده نمونه: پوشه <code>sample_data</code>. پشتیبانی: صفحه اصلی پروژه.</p>"
    ),
    # --- AI key dialog / Settings key status ---
    "Store AI API key": "ذخیرهٔ کلید API هوش مصنوعی",
    "Encrypted by QGIS Authentication on this computer. Never saved in projects, settings or logs.": (
        "با سامانهٔ احراز هویت QGIS روی همین رایانه رمزنگاری می‌شود و هرگز در پروژه، تنظیمات یا لاگ ذخیره نمی‌شود."
    ),
    "A key is already stored securely. Saving replaces it.": (
        "یک کلید به‌صورت امن ذخیره شده است. ذخیرهٔ کلید جدید جایگزین آن می‌شود."
    ),
    "A temporary key is active until QGIS closes.": "یک کلید موقت تا بستن QGIS فعال است.",
    "No key stored yet.": "هنوز کلیدی ذخیره نشده است.",
    "not set": "تنظیم نشده",
    "Provider: {host}": "سرویس‌دهنده: {host}",
    "Local servers usually need no key.": "سرورهای محلی معمولاً کلید لازم ندارند.",
    "API key": "کلید API",
    "Show key": "نمایش کلید",
    "If QGIS asks for a master password, it protects all saved credentials on this computer. GeoDoctor never sees it.": (
        "اگر QGIS رمز اصلی (master password) خواست، این رمز از همهٔ اطلاعات ورود ذخیره‌شده روی این رایانه محافظت می‌کند. "
        "GeoDoctor هرگز آن را نمی‌بیند."
    ),
    "Save securely": "ذخیرهٔ امن",
    "Remove key": "حذف کلید",
    "The key must not contain spaces or line breaks.": "کلید نباید فاصله یا خط جدید داشته باشد.",
    "The key contains invisible characters. Copy it again from your provider.": (
        "کلید نویسهٔ نامرئی دارد. آن را دوباره از سرویس‌دهنده کپی کنید."
    ),
    "This looks too short for an API key.": "این مقدار برای کلید API خیلی کوتاه است.",
    "This is too long for an API key.": "این مقدار برای کلید API خیلی بلند است.",
    "Invalid key.": "کلید نامعتبر است.",
    "Could not save the key. Open QGIS Settings → Options → Authentication, unlock it, then try again.": (
        "ذخیرهٔ کلید ممکن نشد. در QGIS به تنظیمات ← گزینه‌ها ← احراز هویت بروید، قفل را باز کنید و دوباره تلاش کنید."
    ),
    "API key saved securely. Next: Test connection.": "کلید API به‌صورت امن ذخیره شد. قدم بعد: تست اتصال.",
    "Key saved for this QGIS session only. To keep it, unlock Settings → Options → Authentication and save again.": (
        "کلید فقط برای همین اجرای QGIS نگه داشته شد. برای ذخیرهٔ دائمی، تنظیمات ← گزینه‌ها ← احراز هویت را باز کنید و دوباره ذخیره کنید."
    ),
    "Remove the stored AI API key from this computer?": "کلید API ذخیره‌شده از این رایانه حذف شود؟",
    "API key removed.": "کلید API حذف شد.",
    "Key forgotten by GeoDoctor; remove the entry in QGIS Authentication if it remains.": (
        "GeoDoctor کلید را فراموش کرد؛ اگر مدخل آن در احراز هویت QGIS باقی مانده، آن را حذف کنید."
    ),
    "AI settings saved. The key stays in QGIS Authentication.": (
        "تنظیمات هوش مصنوعی ذخیره شد. کلید در احراز هویت QGIS می‌ماند."
    ),
    "● Stored securely": "● به‌صورت امن ذخیره شده",
    "● Temporary (until QGIS closes)": "● موقت (تا بستن QGIS)",
    "○ Not needed for a local server": "○ برای سرور محلی لازم نیست",
    "○ No key stored": "○ کلیدی ذخیره نشده",
    "Change API key…": "تغییر کلید API…",
    "Opens a secure window. The key is encrypted by QGIS Authentication.": (
        "یک پنجرهٔ امن باز می‌شود. کلید با احراز هویت QGIS رمزنگاری می‌شود."
    ),
    "Checks URL, model and key without sending your data.": "آدرس، مدل و کلید را بدون ارسال داده‌های شما بررسی می‌کند.",
    "Saves URL and model only.": "فقط آدرس و مدل را ذخیره می‌کند.",
    "Order: save URL and model → store key (not needed for localhost) → test connection.": (
        "ترتیب: ذخیرهٔ آدرس و مدل ← ذخیرهٔ کلید (برای localhost لازم نیست) ← تست اتصال."
    ),
    # --- Account panel ---
    "Cloud account is not available yet": "حساب ابری هنوز در دسترس نیست",
    "Unavailable": "در دسترس نیست",
    "Not signed in": "وارد نشده‌اید",
    "Offline": "آفلاین",
    "Waiting for browser approval": "در انتظار تأیید در مرورگر",
    "Waiting": "در انتظار",
    "Signed in": "وارد شده‌اید",
    "Connected": "متصل",
    "How sign-in works": "ورود چطور انجام می‌شود",
    "1. Press Sign in — a one-time code appears here.\n2. Approve the code on the website.\n3. This panel signs in by itself.": (
        "۱. «ورود با مرورگر» را بزنید — یک کد یک‌بارمصرف همین‌جا نمایش داده می‌شود.\n"
        "۲. کد را در وب‌سایت تأیید کنید.\n"
        "۳. این پنل خودش وارد حساب می‌شود."
    ),
    "Your password is entered only on the website, never in QGIS. The access token is kept in QGIS Authentication. Offline features need no account.": (
        "رمز عبور فقط در وب‌سایت وارد می‌شود، نه در QGIS. توکن دسترسی در احراز هویت QGIS نگه داشته می‌شود. "
        "قابلیت‌های آفلاین به حساب نیاز ندارند."
    ),
    "Credit balance": "موجودی اعتبار",
    "Used only for paid cloud features. Offline checks stay free.": (
        "فقط برای قابلیت‌های ابری پولی مصرف می‌شود. بررسی‌های آفلاین رایگان می‌مانند."
    ),
    "Your one-time code": "کد یک‌بارمصرف شما",
    "1. Open the approval page and sign in.\n2. Check that the code matches, then approve.\n3. Come back — this panel updates automatically.": (
        "۱. صفحهٔ تأیید را باز کنید و وارد حساب شوید.\n"
        "۲. یکسان بودن کد را بررسی و سپس تأیید کنید.\n"
        "۳. برگردید — این پنل خودکار به‌روز می‌شود."
    ),
    "Keep QGIS open. Never share this code with anyone.": "QGIS را باز نگه دارید. این کد را هرگز به کسی ندهید.",
    "Sign in with browser": "ورود با مرورگر",
    "Refresh": "به‌روزرسانی",
    "Open approval page": "باز کردن صفحهٔ تأیید",
    "Approval page: {url}": "صفحهٔ تأیید: {url}",
    "Code expires in {clock}": "اعتبار کد: {clock}",
    "Approve this code in your browser. This panel updates by itself.": (
        "این کد را در مرورگر تأیید کنید. این پنل خودش به‌روز می‌شود."
    ),
    "Copied ✓": "کپی شد ✓",
    "Loading account…": "در حال دریافت اطلاعات حساب…",
    "Account connected": "حساب متصل است",
    "Offline features work now. Cloud sign-in appears when the service is online.": (
        "قابلیت‌های آفلاین همین حالا کار می‌کنند. ورود ابری پس از راه‌اندازی سرویس فعال می‌شود."
    ),
    "Your session ended. Sign in again.": "نشست شما پایان یافته است. دوباره وارد شوید.",
    "Signed out.": "از حساب خارج شدید.",
    "GeoDoctor AI Compliance Report": "گزارش انطباق GeoDoctor AI",
    "Generated (UTC)": "زمان (UTC)",
    "Rule set": "مجموعه قواعد",
    "Score": "امتیاز",
    "Datasets": "مجموعه‌داده‌ها",
    "Affected features": "عوارض متأثر",
    "pass": "قبول",
    "fail": "رد",
    "not_checked": "بررسی‌نشده",
    # Rule codes shown in the rules table and editor (stored values stay English).
    "invalid_geometry": "هندسه نامعتبر",
    "null_or_empty_geometry": "هندسه خالی",
    "duplicate_geometry": "هندسه تکراری",
    "polygon_overlaps": "همپوشانی چندضلعی",
    "polygon_gaps": "شکاف چندضلعی",
    "crs_expected": "سامانه مختصات مورد انتظار",
    "required_field_empty": "فیلد الزامی خالی",
    "allowed_values_or_range": "مقادیر یا بازه مجاز",
    "field_uniqueness": "یکتایی فیلد",
    "min_area_or_length": "حداقل مساحت یا طول",
    "error": "خطا",
    "warning": "هشدار",
    "info": "اطلاع",
    "manual": "دستی",
    "preset": "قالب",
    "ai_proposed": "پیشنهاد هوش مصنوعی",
    "confirmed": "تأییدشده",
    "needs_review": "نیاز به بازبینی",
    "Parcel identifier should be unique": "شناسه قطعه باید یکتا باشد",
}
