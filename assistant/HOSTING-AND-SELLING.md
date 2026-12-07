# Jarvis — Hosting aur Pro bechne ka guide

## 1. Pro mode kaise kaam karta hai (paise kamana)

- **Malik (aap):** Settings > Jarvis Pro > owner code `` daal kar apne computer par Pro hamesha free unlock karein.
- **Doosre log:** unhe licence code chahiye. 1 month = $25, 5 months = $100.
- **Code banana (do tareeqe):**
  - App ke andar: Settings > Jarvis Pro > "I'm the owner" > owner code + plan > **Create code**.
  - Ya terminal se: `.venv\Scripts\python.exe assistant\make_license.py 5month`
- **Bechne ka tareeqa (Stonic AI jaisa):** buyer aap ko JazzCash/bank/USDT se paise bheje, aap uska code bana kar WhatsApp par de dein, wo Settings mein daal kar Pro unlock kar le. Code uske computer par expiry tak chalta hai.

### Bechne se pehle (ZAROORI)
Ye do secret badal lein, warna koi bhi free code bana sakta hai. `Start Jarvis.bat` chalane se pehle set karein, ya code mein `assistant\server.py` ke upar badal dein:
- `JARVIS_OWNER_CODE` — aapka apna secret owner code
- `JARVIS_LICENSE_SECRET` — codes sign karne wala secret

> Eimandari se: ye halki hifazat hai (secret app ke andar hai). Normal users ke liye theek hai. Poori hifazat ke liye online licence server chahiye — ye aage ka kaam hai.

## 2. Google / online hosting

Ek bohat zaroori baat pehle: **"apps kholna" (open notepad, music chalana) sirf aapke apne computer par chalta hai.** Online host karne par server kisi aur ke computer ko control nahi kar sakta. Online version = chat + web research + image + World Monitor (PC control nahi).

### Free / sasti hosting ke options
- **Render.com (free tier):** sab se asaan. GitHub par code daalein, Render par "New Web Service" banayein. Build: `pip install -r assistant/requirements.txt`. Start: `python assistant/server.py`. Environment mein `JARVIS_PORT=10000`, `HOST=0.0.0.0` set karna parega (code mein `127.0.0.1` ko environment se badalna hoga — ye chhoti tabdeeli main kar doonga jab aap online jana chahein).
- **Google Cloud Run (free tier):** Google hi chahiye to yahi behtar hai. Ek `Dockerfile` chahiye hoga. Free mein har month acha khasa istemal milta hai.
- **Fly.io / Railway:** ye bhi chhote tier dete hain.

### Online jane se pehle jo tabdeeliyan lagengi (main kar doonga)
1. Server ko `0.0.0.0` par bind karna aur port environment se lena.
2. Har user ka apna data alag rakhna (abhi sab ek file mein hai — ek computer ke liye theek, internet ke liye nahi).
3. Login/account system (taake har bande ka Pro aur chats alag hon).
4. Free AI ki rate limit: sab users ek hi server IP se jayenge, is liye jaldi limit lag sakti hai — behtar hai har user apni key de, ya aap paid key lagayein.

Ye kaafi bara kaam hai. Jab aap online jana chahein, bata dein, main step by step karwa doonga.

## 3. Abhi (sirf aapke computer par)
`Start Jarvis.bat` par double-click. Jarvis http://127.0.0.1:8765 par khulta hai, bina internet account ke. Ye bechne ke liye `.exe` banana ho to wo bhi alag kaam hai — bata dein.
