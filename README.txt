FRESHWAY Location Hunter — Render deploy

1) GitHub repository ichiga main.py, requirements.txt va render.yaml fayllarini yuklang.
2) Render -> New -> Background Worker (yoki render.yaml orqali Blueprint) tanlang.
3) Repository va main branchni ulang.
4) Runtime Python, Build Command: pip install -r requirements.txt
   Start Command: python main.py
5) Environment Variables ichida:
   KEY: BOT_TOKEN
   VALUE: BotFather bergan yangi Telegram tokeni (hech kimga yubormang).
6) Deploy qiling.

Eslatma:
- Bu MVP ochiq internet qidiruvini bajaradi. Natijalar to'liq emas va e'lonlar egasi bilan tekshirilishi shart.
- Hozircha OpenAI API yoki YES POS integratsiyasi yo'q.
- Render'da doimiy ishlashi uchun Background Worker tanlang; oddiy Web Service emas.
