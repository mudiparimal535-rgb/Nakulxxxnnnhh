KANHAIYA VIP MASTER RUNNER v13.0 — KEY EDITION
================================================
चलाने के स्टेप (Termux):
  1) ZIP को अपने BOT फोल्डर में एक्सट्रैक्ट करें:   unzip -o KR_MASTER_BOT.zip
  2) अपनी बॉट फाइलें template/ में रखें (main.py में BOT_UID / BOT_PASSWORD मार्कर वाली)
  3) pip install -r requirements.txt         (पहली बार; रनर खुद भी गायब पैकेज इंस्टॉल कर लेता है)
  4) python master_runner.py                  (या क्रैश-प्रूफ:  sh start.sh)

फाइल पूरी है या नहीं:  wc -l master_runner.py   (3190+ लाइन)  और  sha256sum -c CHECKSUM.txt
अधूरी फाइल पर रनर खुद साफ संदेश देकर रुकता है।

अपने-आप बनने वाले फोल्डर:
  template/  यहाँ आपका असली बॉट पैकेज
  users/<telegram_id>/   हर यूजर का अलग फोल्डर (ADD BOT दबाने पर)
  data/      users, accounts, keys, referrals, channels json
  backups/   master_backup_accounts.txt (कभी डिलीट नहीं होता) + archive/ + key_exports/
  logs/      master.log (रनर) ; users/<id>/logs/bot.log (हर यूजर)

सेटिंग्स (कोड छेड़े बिना): settings.example.json को settings.json नाम से कॉपी करें और उसमें
  अपना bot_token, admin_id, admin_name भरें। यह फाइल मिल जाए तो master_runner.py अपने-आप
  उसी को इस्तेमाल करता है (कोड में कुछ भी बदलने की ज़रूरत नहीं)। settings.json न हो तो env
  वेरिएबल (BOT_TOKEN / ADMIN_ID) या फाइल के अंदर का डिफ़ॉल्ट इस्तेमाल होता है।
बाकी ट्यूनिंग अब भी master_runner.py के ऊपर CONFIG में है (REFERRAL_BONUS_MINUTES, AUTO_RESTART_HOURS ...)
एडमिन कमांड: /genkey 1d   /genkeys 50 1d   /admin   /cancel
रंगीन बटन के लिए python-telegram-bot 22.7+ चाहिए।
requirements.txt में मास्टर रनर और बॉट पैकेज — दोनों की लाइब्रेरीज़ हैं।
