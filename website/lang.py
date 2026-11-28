import re
from django.shortcuts import redirect
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme

COOKIE = "sika_lang"
SKIP = ("/admin/", "/api/", "/media/", "/static/")

EXACT = {
    # navigation, footer, titles
    "Programs": "Programu", "News": "Habari", "Events": "Matukio", "Donate": "Changia",
    "My applications": "Maombi yangu", "My mentor": "Mshauri wangu", "Dashboard": "Dashibodi",
    "Log out": "Toka", "Log in": "Ingia", "Join SIKA": "Jiunge na SIKA",
    "SIKA - Youth Empowerment": "SIKA - Uwezeshaji wa Vijana",
    "&copy; SIKA - Youth Empowerment, Kenya |": "&copy; SIKA - Uwezeshaji wa Vijana, Kenya |",
    "Privacy": "Faragha", "Child safeguarding": "Ulinzi wa watoto",
    # home and programs
    "Empowering young people to build their future": "Kuwawezesha vijana kujenga maisha yao ya baadaye",
    "SIKA offers skills training, mentorship and opportunities for Kenyan youth. Join a program today.": "SIKA inatoa mafunzo ya ujuzi, ushauri na fursa kwa vijana wa Kenya. Jiunge na programu leo.",
    "See programs": "Tazama programu", "young people registered": "vijana waliosajiliwa",
    "Open programs": "Programu zilizo wazi", "Learn more": "Soma zaidi",
    "No programs are open right now. Please check back soon.": "Hakuna programu zilizo wazi kwa sasa. Tafadhali rudi hivi karibuni.",
    "Apply": "Omba", "Log in to apply": "Ingia ili uombe", "You have applied": "Umeomba", "Full": "Imejaa",
    "Skills training": "Mafunzo ya ujuzi", "Mentorship": "Ushauri", "Entrepreneurship": "Ujasiriamali", "Life skills": "Stadi za maisha",
    # register and login
    "Already registered?": "Tayari umesajiliwa?", "New here?": "Wewe ni mpya?",
    "Create my account": "Fungua akaunti yangu", "Forgot your password?": "Umesahau nenosiri lako?",
    "First name": "Jina la kwanza", "Last name": "Jina la mwisho", "Username": "Jina la mtumiaji",
    "Password": "Nenosiri", "Phone": "Simu", "Date of birth": "Tarehe ya kuzaliwa", "Gender": "Jinsia",
    "County": "Kaunti", "Education level": "Kiwango cha elimu", "Skills": "Ujuzi", "Interests": "Mambo unayopenda",
    "Email (used to reset your password)": "Barua pepe (kwa kubadilisha nenosiri)",
    "Guardian name (if under 18)": "Jina la mlezi (kama una chini ya miaka 18)",
    "Guardian phone (if under 18)": "Simu ya mlezi (kama una chini ya miaka 18)",
    "My guardian consents (required if under 18)": "Mlezi wangu amekubali (inahitajika kama una chini ya miaka 18)",
    "I agree to SIKA storing my information to run its programs": "Nakubali SIKA ihifadhi taarifa zangu ili kuendesha programu zake",
    "At least 8 characters.": "Angalau herufi 8.",
    "Female": "Mwanamke", "Male": "Mwanamume", "Other / prefer not to say": "Nyingine / sipendi kusema",
    "Primary": "Msingi", "Secondary": "Sekondari", "College / TVET": "Chuo / TVET", "University": "Chuo kikuu", "None": "Hakuna",
    # applications
    "Program": "Programu", "Status": "Hali", "Applied": "Imeombwa", "Approved": "Imekubaliwa",
    "Rejected": "Imekataliwa", "Completed": "Imekamilika", "Dropped out": "Ameacha",
    "You have not applied to any program yet.": "Bado hujaomba programu yoyote.", "Browse programs": "Tazama programu",
    # news and events
    "News and stories": "Habari na hadithi", "All": "Zote", "Success stories": "Hadithi za mafanikio",
    "Success story": "Hadithi ya mafanikio",
    "Nothing published yet. Please check back soon.": "Bado hakuna kilichochapishwa. Tafadhali rudi hivi karibuni.",
    "&larr; Back to news and stories": "&larr; Rudi kwenye habari na hadithi",
    "Upcoming events": "Matukio yajayo", "Register": "Jisajili", "Log in to register": "Ingia ili ujisajili",
    "You are registered": "Umesajiliwa", "Registration closed": "Usajili umefungwa",
    "No upcoming events right now. Please check back soon.": "Hakuna matukio yajayo kwa sasa. Tafadhali rudi hivi karibuni.",
    # mentor
    "Goals:": "Malengo:", "Sessions": "Vikao", "No sessions logged yet.": "Bado hakuna vikao vilivyorekodiwa.",
    "Active": "Inaendelea", "Paused": "Imesitishwa",
    "You have not been matched with a mentor yet. SIKA staff will contact you when a match is ready.": "Bado hujapangiwa mshauri. Wafanyakazi wa SIKA watawasiliana nawe mara mshauri atakapopatikana.",
    # donate
    "Support young people": "Saidia vijana", "How to give": "Jinsi ya kutoa",
    "Open": "Fungua", "on your phone and choose": "kwenye simu yako kisha chagua", ", then": ", kisha",
    "Enter Till number": "Weka namba ya Till", "Enter your amount and your M-Pesa PIN.": "Weka kiasi chako na PIN yako ya M-Pesa.",
    "Copy the": "Nakili", "confirmation code": "msimbo wa uthibitisho",
    "from the SMS and enter it below, so we can match your gift.": "kutoka kwenye SMS na uuweke hapa chini ili tuweze kuhusisha mchango wako.",
    "Your gift funds training, mentorship and opportunities. You will get an M-Pesa prompt on your phone. Enter your PIN to finish.": "Mchango wako unafadhili mafunzo, ushauri na fursa. Utapata ujumbe wa M-Pesa kwenye simu yako. Weka PIN yako ili kukamilisha.",
    "Submit my donation": "Wasilisha mchango wangu", "Donate with M-Pesa": "Changia kwa M-Pesa",
    "Your name (optional)": "Jina lako (si lazima)", "Email (optional, for a receipt)": "Barua pepe (si lazima, kwa risiti)",
    "Your M-Pesa phone number": "Namba yako ya simu ya M-Pesa", "M-Pesa phone number": "Namba yako ya simu ya M-Pesa",
    "Amount (KES)": "Kiasi (KES)", "M-Pesa confirmation code": "Msimbo wa uthibitisho wa M-Pesa",
    "Support a program": "Saidia programu", "Where it is needed most": "Panapohitajika zaidi",
    "For example 0712345678": "Kwa mfano 0712345678",
    "From the SMS after you pay, e.g. SHK4X7ABC1": "Kutoka kwenye SMS baada ya kulipa, mfano SHK4X7ABC1",
    "Thank you!": "Asante!", "We confirmed your donation of": "Tumethibitisha mchango wako wa",
    ". It will go straight to helping young people.": ". Utaenda moja kwa moja kusaidia vijana.",
    "Back home": "Rudi mwanzo", "Payment not completed": "Malipo hayajakamilika",
    "The payment did not go through. No money was taken. You can try again.": "Malipo hayakufanikiwa. Hakuna pesa iliyokatwa. Unaweza kujaribu tena.",
    "Try again": "Jaribu tena", "Thank you, we have your details": "Asante, tumepokea taarifa zako",
    "Waiting for payment...": "Inasubiri malipo...",
    "Check your phone and enter your M-Pesa PIN. This page updates by itself.": "Angalia simu yako na uweke PIN yako ya M-Pesa. Ukurasa huu husasishwa wenyewe.",
    # password reset
    "Enter the email you registered with and we will send you a link to choose a new password.": "Weka barua pepe uliyotumia kujisajili nasi tutakutumia kiungo cha kuchagua nenosiri jipya.",
    "Email": "Barua pepe", "Send reset link": "Tuma kiungo cha kubadilisha", "Check your email": "Angalia barua pepe yako",
    "If an account exists for that email, we have sent a link to reset the password. It may take a few minutes. Check your spam folder too.": "Kama akaunti ipo kwa barua pepe hiyo, tumetuma kiungo cha kubadilisha nenosiri. Inaweza kuchukua dakika chache. Angalia pia folda ya spam.",
    "Back to log in": "Rudi kuingia", "Choose a new password": "Chagua nenosiri jipya",
    "New password": "Nenosiri jipya", "New password confirmation": "Thibitisha nenosiri jipya",
    "Save new password": "Hifadhi nenosiri jipya", "This link is no longer valid": "Kiungo hiki hakifanyi kazi tena",
    "It may have expired or already been used.": "Huenda muda wake umeisha au kimeshatumika.",
    "Request a new link": "Omba kiungo kipya", "Password changed": "Nenosiri limebadilishwa",
    "You can now log in with your new password.": "Sasa unaweza kuingia kwa nenosiri lako jipya.",
    # messages and errors
    "Application sent! We will review it soon.": "Ombi limetumwa! Tutalipitia hivi karibuni.",
    "Welcome to SIKA! Your account is ready.": "Karibu SIKA! Akaunti yako iko tayari.",
    "You have already applied to this program.": "Tayari umeomba programu hii.",
    "Sorry, this program is full.": "Samahani, programu hii imejaa.",
    "Guardian consent is required to apply.": "Idhini ya mlezi inahitajika ili kuomba.",
    "Only registered youth accounts can apply.": "Akaunti za vijana waliosajiliwa pekee ndizo zinaweza kuomba.",
    "You are registered. See you there!": "Umesajiliwa. Tutaonana huko!",
    "Only registered youth accounts can register for events.": "Akaunti za vijana waliosajiliwa pekee ndizo zinaweza kujisajili kwa matukio.",
    "You are already registered for this event.": "Tayari umesajiliwa kwa tukio hili.",
    "Sorry, this event is full.": "Samahani, tukio hili limejaa.",
    "This username is already taken.": "Jina hili la mtumiaji tayari limechukuliwa.",
    "This email is already registered.": "Barua pepe hii tayari imesajiliwa.",
    "Date cannot be in the future.": "Tarehe haiwezi kuwa ya siku zijazo.",
    "Under-18s need a guardian name and guardian consent.": "Walio chini ya miaka 18 wanahitaji jina la mlezi na idhini ya mlezi.",
    "You must agree to register.": "Lazima ukubali ili ujisajili.",
    "Enter a valid Safaricom number like 0712345678.": "Weka namba sahihi ya Safaricom kama 0712345678.",
    "That code does not look right. Copy it from the M-Pesa SMS.": "Msimbo huo hauonekani sahihi. Uinakili kutoka kwenye SMS ya M-Pesa.",
    "This code has already been recorded.": "Msimbo huu tayari umerekodiwa.",
    "Pay to the Till first, then enter the confirmation code from the SMS.": "Lipa kwa Till kwanza, kisha weka msimbo wa uthibitisho kutoka kwenye SMS.",
    "We could not start the M-Pesa payment. Please try again.": "Hatukuweza kuanzisha malipo ya M-Pesa. Tafadhali jaribu tena.",
}

PATTERNS = [
    (re.compile(r"^(\d+) spots left$"), r"nafasi \1 zimebaki"),
    (re.compile(r"^Starts (.+?) - ends (.+)$"), r"Inaanza \1 - inaisha \2"),
    (re.compile(r"^Starts (.+)$"), r"Inaanza \1"),
    (re.compile(r"^(.+\d\d:\d\d) at (.+)$"), r"\1 katika \2"),
    (re.compile(r"^Since (.+?)( - .+)?$"), r"Tangu \1\2"),
    (re.compile(r"^(.+?) \((\d+) min\)(.*)$"), r"\1 (dakika \2)\3"),
    (re.compile(r"^M-Pesa receipt: (.+)$"), r"Risiti ya M-Pesa: \1"),
    (re.compile(r"^Our finance team will confirm your KES (\d+) gift against the M-Pesa records\. Reference code:$"),
     r"Timu yetu ya fedha itathibitisha mchango wako wa KES \1 kulingana na rekodi za M-Pesa. Msimbo wa kumbukumbu:"),
]

TAG = re.compile(r"(<[^>]*>)")


def _tr(core):
    if core in EXACT:
        return EXACT[core]
    for rx, rep in PATTERNS:
        if rx.match(core):
            return rx.sub(rep, core)
    m = re.match(r"^(.*) - SIKA$", core)
    if m and m.group(1) in EXACT:
        return EXACT[m.group(1)] + " - SIKA"
    return None


def translate_text(text):
    core = text.strip()
    if not core:
        return text
    lead = text[: len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    out = _tr(core)
    if out is None and core.endswith(":"):
        base = _tr(core[:-1].rstrip())
        if base is not None:
            out = base + ":"
    return lead + (core if out is None else out) + trail


def translate_html(html):
    parts = TAG.split(html)
    skip = None
    for i, part in enumerate(parts):
        if i % 2:
            low = part.lower()
            if skip:
                if low.startswith("</" + skip):
                    skip = None
            elif low.startswith("<script") or low.startswith("<style"):
                skip = low[1:].split()[0].strip(">")
        elif not skip:
            parts[i] = translate_text(part)
    return "".join(parts).replace('<html lang="en">', '<html lang="sw">')


class LanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        use_sw = request.COOKIES.get(COOKIE) == "sw" and not request.path.startswith(SKIP)
        if use_sw:
            translation.activate("sw")
        try:
            response = self.get_response(request)
        finally:
            if use_sw:
                translation.deactivate()
        if use_sw and not response.streaming and "text/html" in response.get("Content-Type", ""):
            html = response.content.decode(response.charset)
            response.content = translate_html(html).encode(response.charset)
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response


def set_language(request, code):
    nxt = request.GET.get("next", "/")
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        nxt = "/"
    response = redirect(nxt)
    if code in ("sw", "en"):
        response.set_cookie(COOKIE, code, max_age=365 * 24 * 3600, samesite="Lax")
    return response

EXACT.update({
    "Your future starts here.": "Maisha yako ya baadaye huanzia hapa.",
    "Skills, mentors and opportunities for young Kenyans. Log in or join SIKA today.": "Ujuzi, washauri na fursa kwa vijana wa Kenya. Ingia au jiunge na SIKA leo.",
})

EXACT.update({
    "Profile": "Wasifu", "My profile": "Wasifu wangu",
    "Your name, date of birth and gender can only be changed by SIKA staff.": "Jina lako, tarehe ya kuzaliwa na jinsia vinaweza kubadilishwa na wafanyakazi wa SIKA pekee.",
    "Save changes": "Hifadhi mabadiliko", "Delete my account": "Futa akaunti yangu",
    "You can ask us to erase your account and your data at any time.": "Unaweza kuomba tufute akaunti yako na taarifa zako wakati wowote.",
    "This permanently deletes your account, applications, event registrations and mentoring records. It cannot be undone.": "Hii inafuta kabisa akaunti yako, maombi, usajili wa matukio na rekodi za ushauri. Haiwezi kurudishwa.",
    "Yes, delete everything": "Ndiyo, futa kila kitu", "Cancel": "Ghairi",
    "Email (used to reset your password)": "Barua pepe (kwa kubadilisha nenosiri)",
    "Profile updated.": "Wasifu umesasishwa.",
    "Your account and data have been deleted.": "Akaunti yako na taarifa zako zimefutwa.",
    "That password is not correct.": "Nenosiri hilo si sahihi.",
    "Only youth accounts have a profile page.": "Akaunti za vijana pekee ndizo zina ukurasa wa wasifu.",
    "Staff accounts must be removed by an administrator.": "Akaunti za wafanyakazi zinaondolewa na msimamizi.",
})
