"""Dasturlashni o'rgatuvchi Telegram bot. Qo'shimcha kutubxona kerak emas."""
import html
import json
import os
import time
import urllib.request

# BotFather bergan tokenni qo'shtirnoq ichiga yozing
TOKEN = os.getenv("BOT_TOKEN", "TOKENNI_SHU_YERGA_YOZING")

# Har bir dars: (mavzu, tushuntirish, kod)
# Yangi til yoki dars qo'shish uchun shu ro'yxatni to'ldiring.
DARSLAR = {
    "Python": [
        ("Ekranga chiqarish", "print() matnni ekranga chiqaradi.", 'print("Salom, dunyo!")'),
        ("O'zgaruvchilar", "O'zgaruvchi qiymatni saqlaydi.", 'ism = "Ali"\nyosh = 15\nprint(ism, yosh)'),
        ("Shart", "if shartni tekshiradi.", 'yosh = 18\nif yosh >= 18:\n    print("Katta")\nelse:\n    print("Kichik")'),
        ("Sikl", "for amalni takrorlaydi.", "for i in range(1, 6):\n    print(i)"),
        ("Funksiya", "Funksiya kodni qayta ishlatishga yordam beradi.", "def qoshish(a, b):\n    return a + b\n\nprint(qoshish(2, 3))"),
    ],
    "JavaScript": [
        ("Ekranga chiqarish", "console.log() natijani konsolga chiqaradi.", 'console.log("Salom!");'),
        ("O'zgaruvchilar", "let o'zgaradi, const o'zgarmaydi.", 'let yosh = 15;\nconst ism = "Ali";'),
        ("Shart", "if shartni tekshiradi.", 'if (yosh >= 18) {\n  console.log("Katta");\n}'),
        ("Sikl", "for amalni takrorlaydi.", "for (let i = 1; i <= 5; i++) {\n  console.log(i);\n}"),
    ],
    "HTML": [
        ("Sahifa tuzilishi", "HTML veb sahifaning skeleti.", "<!DOCTYPE html>\n<html>\n  <body>\n    <h1>Salom</h1>\n  </body>\n</html>"),
        ("Havola va rasm", "a havola, img rasm qo'yadi.", '<a href="https://example.com">Havola</a>\n<img src="rasm.jpg" alt="Rasm">'),
    ],
    "CSS": [
        ("Rang va shrift", "CSS sahifani bezaydi.", "h1 {\n  color: blue;\n  font-size: 32px;\n}"),
        ("Markazlash", "flex elementlarni joylashtiradi.", ".quti {\n  display: flex;\n  justify-content: center;\n}"),
    ],
    "Java": [
        ("Birinchi dastur", "Dastur main metodidan boshlanadi.", 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Salom");\n    }\n}'),
        ("O'zgaruvchilar", "Har bir o'zgaruvchining turi bor.", 'int yosh = 15;\nString ism = "Ali";'),
    ],
    "C++": [
        ("Birinchi dastur", "cout ekranga chiqaradi.", '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Salom";\n    return 0;\n}'),
        ("Kiritish", "cin foydalanuvchidan qiymat oladi.", "int son;\ncin >> son;\ncout << son * 2;"),
    ],
    "SQL": [
        ("Ma'lumot olish", "SELECT jadvaldan ma'lumot oladi.", "SELECT ism, yosh FROM oquvchilar;"),
        ("Filtrlash", "WHERE shart qo'yadi.", "SELECT * FROM oquvchilar\nWHERE yosh > 15;"),
    ],
}

DARSLAR['C'] = [('Birinchi dastur', 'printf() ekranga chiqaradi.', '#include <stdio.h>\n\nint main(void) {\n    printf("Salom\\n");\n    return 0;\n}'), ('Sikl', 'for amalni takrorlaydi.', 'for (int i = 0; i < 5; i++) {\n    printf("%d\\n", i);\n}')]
DARSLAR['C#'] = [('Birinchi dastur', 'Console.WriteLine() ekranga chiqaradi.', 'using System;\n\nclass Program {\n    static void Main() {\n        Console.WriteLine("Salom");\n    }\n}'), ("O'zgaruvchilar", "Har bir o'zgaruvchining turi bor.", 'int yosh = 15;\nstring ism = "Ali";')]
DARSLAR['PHP'] = [('Birinchi dastur', 'echo matn chiqaradi.', '<?php\necho "Salom";'), ("O'zgaruvchilar", "O'zgaruvchi $ bilan boshlanadi.", '<?php\n$ism = "Ali";\necho "Salom, $ism";')]
DARSLAR['TypeScript'] = [('Turlar', "TypeScript JavaScriptga turlar qo'shadi.", 'let yosh: number = 15;\nlet ism: string = "Ali";'), ('Funksiya', 'Parametr va natija turi yoziladi.', 'function qoshish(a: number, b: number): number {\n  return a + b;\n}')]
DARSLAR['Kotlin'] = [('Birinchi dastur', 'Dastur main funksiyasidan boshlanadi.', 'fun main() {\n    println("Salom")\n}'), ("O'zgaruvchilar", "val o'zgarmaydi, var o'zgaradi.", 'val ism = "Ali"\nvar yosh = 15')]
DARSLAR['Swift'] = [('Ekranga chiqarish', 'print() matn chiqaradi.', 'print("Salom")'), ("O'zgaruvchilar", "let o'zgarmaydi, var o'zgaradi.", 'let ism = "Ali"\nvar yosh = 15')]
DARSLAR['Dart'] = [('Birinchi dastur', 'Dart Flutter ilovalarida ishlatiladi.', "void main() {\n  print('Salom');\n}"), ("Ro'yxat", 'List bir nechta qiymat saqlaydi.', 'List<int> sonlar = [1, 2, 3];\nprint(sonlar[0]);')]
DARSLAR['Go'] = [('Birinchi dastur', 'Dastur main funksiyasidan boshlanadi.', 'package main\n\nimport "fmt"\n\nfunc main() {\n    fmt.Println("Salom")\n}'), ('Sikl', 'Go tilida sikl faqat for.', 'for i := 0; i < 5; i++ {\n    fmt.Println(i)\n}')]
DARSLAR['Rust'] = [('Birinchi dastur', 'println! ekranga chiqaradi.', 'fn main() {\n    println!("Salom");\n}'), ("O'zgaruvchilar", "mut yozilsa qiymat o'zgaradi.", 'let mut son = 5;\nson += 1;')]
DARSLAR['Git'] = [('Boshlash', 'Git kod tarixini saqlaydi.', 'git init\ngit add .\ngit commit -m "Birinchi"'), ('Tarmoqlar', 'Tarmoqda alohida ishlash mumkin.', 'git switch -c yangi\ngit switch -')]

DARSLAR["Python"] += [('Kiritish', "input() foydalanuvchidan matn oladi, int() songa aylantiradi.\n\n✍️ Vazifa: ikki son so'rab, yig'indisini chiqaring.", 'yosh = int(input("Yoshingiz: "))\nprint("Keyingi yil:", yosh + 1)'), ('While sikli', 'while shart rost ekan takrorlaydi.\n\n✍️ Vazifa: 10 dan 1 gacha sanang.', 'son = 1\nwhile son <= 5:\n    print(son)\n    son += 1'), ("Ro'yxat", "Ro'yxat bir nechta qiymat saqlaydi.\n\n✍️ Vazifa: 5 ta do'stingiz ismini chiqaring.", 'mevalar = ["olma", "nok"]\nmevalar.append("uzum")\nfor meva in mevalar:\n    print(meva)'), ("Lug'at", "Lug'at kalit va qiymat saqlaydi.\n\n✍️ Vazifa: o'zingiz haqingizda lug'at tuzing.", 'oyinchi = {"ism": "Ali", "ball": 0}\noyinchi["ball"] += 10\nprint(oyinchi)'), ('Tasodifiy son', "random moduli o'yinlarda juda kerak.\n\n✍️ Vazifa: o'yin kubigini yasang.", 'import random\n\nprint(random.randint(1, 6))')]
DARSLAR["O'yin yaratish"] = [('Sonni top', "Birinchi o'yiningiz. Kodni faylga yozib ishga tushiring.\n\n✍️ Vazifa: urinishlar sonini sanang.", 'import random\n\nsir = random.randint(1, 100)\nwhile True:\n    son = int(input("Son: "))\n    if son < sir:\n        print("Kattaroq")\n    elif son > sir:\n        print("Kichikroq")\n    else:\n        print("Topdingiz!")\n        break'), ("Tosh, qaychi, qog'oz", "Kompyuterga qarshi o'yin.\n\n✍️ Vazifa: 3 raundli qiling va hisob yuriting.", 'import random\n\nyutadi = {"tosh": "qaychi", "qaychi": "qogoz", "qogoz": "tosh"}\nsiz = input("tosh, qaychi yoki qogoz: ")\nkomp = random.choice(list(yutadi))\nprint("Kompyuter:", komp)\nif siz not in yutadi:\n    print("Noto\'g\'ri so\'z")\nelif siz == komp:\n    print("Durang")\nelif yutadi[siz] == komp:\n    print("Yutdingiz!")\nelse:\n    print("Yutqazdingiz")'), ('Grafik oyna', "Avval terminalda: pip install pygame\n\n✍️ Vazifa: oyna rangini o'zgartiring.", 'import pygame\n\npygame.init()\noyna = pygame.display.set_mode((600, 400))\nsoat = pygame.time.Clock()\nishlayapti = True\nwhile ishlayapti:\n    for h in pygame.event.get():\n        if h.type == pygame.QUIT:\n            ishlayapti = False\n    oyna.fill((30, 30, 60))\n    pygame.display.flip()\n    soat.tick(60)\npygame.quit()'), ('Harakatlanuvchi qahramon', "Strelkalar bilan kvadratni boshqaring (pygame kerak).\n\n✍️ Vazifa: yuqori va pastga harakat qo'shing.", 'import pygame\n\npygame.init()\noyna = pygame.display.set_mode((600, 400))\nsoat = pygame.time.Clock()\nx = 275\nishlayapti = True\nwhile ishlayapti:\n    for h in pygame.event.get():\n        if h.type == pygame.QUIT:\n            ishlayapti = False\n    tugma = pygame.key.get_pressed()\n    if tugma[pygame.K_LEFT]:\n        x -= 5\n    if tugma[pygame.K_RIGHT]:\n        x += 5\n    x = max(0, min(550, x))\n    oyna.fill((30, 30, 60))\n    pygame.draw.rect(oyna, (255, 200, 0), (x, 300, 50, 50))\n    pygame.display.flip()\n    soat.tick(60)\npygame.quit()')]

# Bo'lim nomi: shu bo'limdagi tillar
BOLIMLAR = {
    "🎮 O'yin yaratish yo'li": ["Python", "O'yin yaratish"],
    "🌐 Veb sayt": ["HTML", "CSS", "JavaScript", "TypeScript", "PHP"],
    "📱 Mobil ilova": ["Kotlin", "Swift", "Dart"],
    "🤖 Bot va avtomatlashtirish": ["Python"],
    "⚙️ Tizim va o'yinlar": ["C", "C++", "C#", "Rust"],
    "🏢 Server dasturlari": ["Java", "Go"],
    "🗄 Baza va vositalar": ["SQL", "Git"],
}


def api(usul, **malumot):
    sorov = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{usul}",
        data=json.dumps(malumot).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(sorov, timeout=60) as javob:
        return json.load(javob)["result"]


def bolimlar_menyusi():
    return {"inline_keyboard": [[{"text": nom, "callback_data": f"b|{i}"}]
                                for i, nom in enumerate(BOLIMLAR)]}


def tillar_menyusi(i):
    qatorlar = [[{"text": til, "callback_data": f"t|{til}"}]
                for til in list(BOLIMLAR.values())[i]]
    qatorlar.append([{"text": "⬅️ Bo'limlar", "callback_data": "menu"}])
    return {"inline_keyboard": qatorlar}


def darslar_menyusi(til):
    qatorlar = [[{"text": f"{i + 1}. {d[0]}", "callback_data": f"d|{til}|{i}"}]
                for i, d in enumerate(DARSLAR[til])]
    qatorlar.append([{"text": "⬅️ Bo'limlar", "callback_data": "menu"}])
    return {"inline_keyboard": qatorlar}


def dars_sahifasi(til, i):
    mavzu, izoh, kod = DARSLAR[til][i]
    matn = (f"<b>{html.escape(til)}: {html.escape(mavzu)}</b>\n\n"
            f"{html.escape(izoh)}\n\n<pre>{html.escape(kod)}</pre>")
    tugmalar = []
    if i + 1 < len(DARSLAR[til]):
        tugmalar.append([{"text": "Keyingi dars ➡️", "callback_data": f"d|{til}|{i + 1}"}])
    tugmalar.append([{"text": "📚 Darslar", "callback_data": f"t|{til}"}])
    return matn, {"inline_keyboard": tugmalar}


def qayta_ishlash(yangilik):
    if "message" in yangilik:
        xabar = yangilik["message"]
        buyruq = xabar.get("text", "").split(" ")[0].split("@")[0]
        if buyruq in ("/start", "/darslar"):
            api("sendMessage", chat_id=xabar["chat"]["id"],
                text="Salom! Bo'lim tanlang:", reply_markup=bolimlar_menyusi())
    elif "callback_query" in yangilik:
        bosildi = yangilik["callback_query"]
        api("answerCallbackQuery", callback_query_id=bosildi["id"])
        qismlar = bosildi["data"].split("|")
        qoshimcha = {}
        if qismlar[0] == "b":
            matn, menyu = "Tilni tanlang:", tillar_menyusi(int(qismlar[1]))
        elif qismlar[0] == "t":
            matn, menyu = f"{qismlar[1]} darslari:", darslar_menyusi(qismlar[1])
        elif qismlar[0] == "d":
            matn, menyu = dars_sahifasi(qismlar[1], int(qismlar[2]))
            qoshimcha["parse_mode"] = "HTML"
        else:
            matn, menyu = "Bo'lim tanlang:", bolimlar_menyusi()
        api("editMessageText", chat_id=bosildi["message"]["chat"]["id"],
            message_id=bosildi["message"]["message_id"],
            text=matn, reply_markup=menyu, **qoshimcha)


def main():
    print("Bot ishga tushdi. To'xtatish: Ctrl+C")
    keyingi = 0
    while True:
        try:
            for yangilik in api("getUpdates", offset=keyingi, timeout=30):
                keyingi = yangilik["update_id"] + 1
                try:
                    qayta_ishlash(yangilik)
                except Exception as xato:
                    print("Xabarda xato:", xato)
        except Exception as xato:
            print("Ulanishda xato:", xato)
            time.sleep(5)


if __name__ == "__main__":
    main()
