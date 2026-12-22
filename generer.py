"""Génère les pages publiques d'Archery Score (politique de confidentialité, suppression du compte).

La politique vient des textes de l'application : une seule source, le site ne peut pas dire autre chose.

    python generer.py /chemin/vers/le/depot/archery-score [référence git, origin/master par défaut]
"""
import html
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
APP = "Archery-Score/Archery-Score/"
MAIL = "Archeryscore@gmail.com"

UI = {
    "fr": dict(file="Localization.fr.resx", privacy="confidentialite.html", delete="suppression-compte.html",
               privacy_title="Politique de confidentialité", delete_title="Supprimer votre compte et vos données",
               updated="Dernière mise à jour : {}", other="English", home="Accueil",
               intro="L'application de tir à l'arc pour noter vos scores et suivre vos progrès.", date="%d/%m/%Y"),
    "en": dict(file="Localization.resx", privacy="privacy.html", delete="delete-account.html",
               privacy_title="Privacy policy", delete_title="Delete your account and data",
               updated="Last updated: {}", other="Français", home="Home",
               intro="The archery app to record your scores and follow your progress.", date="%Y-%m-%d"),
}

DELETE = {
    "fr": """
<p>Cette page concerne l'application <strong>Archery Score</strong>, éditée par <strong>Scorp Software</strong>. Le compte est facultatif : si vous ne vous êtes jamais connecté avec Google, vous n'avez pas de compte à supprimer.</p>
<h2>Depuis l'application</h2>
<ol>
<li>Ouvrez le menu, puis touchez votre nom pour afficher <strong>Mon profil</strong>.</li>
<li>Dans la partie sur le compte et la synchronisation, touchez <strong>Supprimer mon compte</strong>.</li>
<li>Confirmez. La suppression est immédiate et définitive.</li>
</ol>
<h2>Sans l'application</h2>
<p>Écrivez à {mail}, depuis l'adresse Google de votre compte, avec l'objet « Suppression de compte ». Votre compte est supprimé et vous recevez une réponse dans un délai d'un mois.</p>
<p><a class="button" href="mailto:Archeryscore@gmail.com?subject=Suppression%20de%20compte">Demander par e-mail</a></p>
<h2>Ce qui est supprimé</h2>
<ul>
<li>Votre compte en ligne : identifiant Google, e-mail, nom et lien de votre photo.</li>
<li>Vos amis et vos demandes d'amis.</li>
<li>Vos matchs sur deux téléphones : invitations, scores et résultats enregistrés en ligne.</li>
</ul>
<h2>Ce qui n'est pas supprimé avec le compte</h2>
<ul>
<li><strong>Les données de votre téléphone</strong> (séances, matériel, profil, mesures de posture, photos de cible gardées). Désinstallez l'application pour tout effacer. Sans désinstaller : Réglages › Effacer toutes les données pour les séances, le matériel, le profil et la posture ; Réglages › Photos de cible › Supprimer pour les photos.</li>
<li><strong>Les vidéos que vous avez enregistrées</strong> : elles sont dans la galerie de votre téléphone, dossier Movies/ArcheryScore.</li>
<li><strong>Votre sauvegarde Google Drive</strong>, que l'éditeur ne peut pas voir. Supprimez le dossier « ArcheryScoreData » de votre Drive, puis retirez l'accès de l'application sur <a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</li>
<li><strong>Le résultat de vos matchs passés</strong> sur le téléphone de vos adversaires.</li>
<li><strong>Les mesures d'utilisation Microsoft Clarity</strong>, si vous les aviez acceptées : elles ne sont pas liées à votre compte et disparaissent 30 jours après leur enregistrement.</li>
<li><strong>Vos e-mails à l'éditeur</strong> : gardés le temps de vous répondre, puis 3 ans au plus.</li>
</ul>
<h2>Supprimer des données sans supprimer le compte</h2>
<p><strong>Photos de cible envoyées pour améliorer la détection :</strong> elles arrivent sans votre identité. Écrivez à {mail} en indiquant la date et l'heure des volées concernées. Elles sont supprimées du serveur, puis disparaissent des sauvegardes en un an environ. Sans demande de votre part, elles sont gardées tant qu'elles servent à entraîner la détection.</p>
<p>Pour toute autre donnée, écrivez à la même adresse. Le détail figure dans la <a href="confidentialite.html">politique de confidentialité</a>.</p>
""",
    "en": """
<p>This page is about the <strong>Archery Score</strong> app, published by <strong>Scorp Software</strong>. The account is optional: if you never signed in with Google, you have no account to delete.</p>
<h2>From the app</h2>
<ol>
<li>Open the menu, then tap your name to show <strong>My profile</strong>.</li>
<li>In the account and sync section, tap <strong>{delete_label}</strong>.</li>
<li>Confirm. Deletion is immediate and permanent.</li>
</ol>
<h2>Without the app</h2>
<p>Write to {mail}, from your account's Google address, with the subject “Account deletion”. Your account is deleted and you receive a reply within one month.</p>
<p><a class="button" href="mailto:Archeryscore@gmail.com?subject=Account%20deletion">Request by email</a></p>
<h2>What is deleted</h2>
<ul>
<li>Your online account: Google identifier, email, name and link to your photo.</li>
<li>Your friends and friend requests.</li>
<li>Your two-phone matches: invitations, scores and results saved online.</li>
</ul>
<h2>What is not deleted with the account</h2>
<ul>
<li><strong>The data on your phone</strong> (sessions, equipment, profile, posture measurements, target photos kept). Uninstall the app to erase everything. Without uninstalling: Settings › {erase_label} for sessions, equipment, profile and posture; Settings › Target photos › Delete for the photos.</li>
<li><strong>The videos you saved</strong>: they are in your phone's gallery, in the Movies/ArcheryScore folder.</li>
<li><strong>Your Google Drive backup</strong>, which the publisher cannot see. Delete the “ArcheryScoreData” folder from your Drive, then remove the app's access at <a href="https://myaccount.google.com/permissions">myaccount.google.com/permissions</a>.</li>
<li><strong>The result of your past matches</strong> on your opponents' phones.</li>
<li><strong>Microsoft Clarity usage data</strong>, if you had accepted it: it is not linked to your account and disappears 30 days after it was recorded.</li>
<li><strong>Your emails to the publisher</strong>: kept as long as needed to reply, then 3 years at most.</li>
</ul>
<h2>Delete data without deleting the account</h2>
<p><strong>Target photos sent to improve detection:</strong> they arrive without your identity. Write to {mail} with the date and time of the ends concerned. They are deleted from the server, then disappear from the backups within about a year. Unless you ask, they are kept as long as they are used to train the detection.</p>
<p>For any other data, write to the same address. Details are in the <a href="privacy.html">privacy policy</a>.</p>
""",
}

MAIL_LINK = f'<a href="mailto:{MAIL}">{MAIL}</a>'


def policy_html(text: str) -> str:
    out, items = [], []

    def flush():
        if items:
            out.append("<ul>\n" + "\n".join(f"<li>{i}</li>" for i in items) + "\n</ul>")
            items.clear()

    for line in text.splitlines():
        line = html.escape(line.strip(), quote=False).replace(MAIL, MAIL_LINK)
        line = re.sub(r"(?<![\w/.@])((?:myaccount\.google\.com|policies\.google\.com|developers\.google\.com|microsoft\.com)/[\w/-]+|cnil\.fr)", r'<a href="https://\1">\1</a>', line)
        if line.startswith("• "):
            items.append(line[2:])
            continue
        flush()
        if not line:
            continue
        if m := re.fullmatch(r"(\d+)\. (.+)", line):
            out.append(f'<h2 id="s{m[1]}">{m[1]}. {m[2]}</h2>')
        elif re.fullmatch(r".{1,80}\((facultatif|optional)\)|Composant Google ML Kit|Google ML Kit component|Autorisations demandées\s:|Permissions requested:", line):
            title = line.rstrip(": \u00a0")
            out.append(f"<h3>{title}</h3>")
        else:
            out.append(f"<p>{line}</p>")
    flush()
    return "\n".join(out)


def page(lang: str, title: str, body: str, other: str) -> str:
    ui = UI[lang]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Archery Score</title>
<link rel="icon" href="logo.png">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><a class="brand" href="index.html"><img src="logo.png" alt="" width="40" height="40">Archery Score</a><a href="{other}" hreflang="{'en' if lang == 'fr' else 'fr'}">{ui['other']}</a></header>
<main>
<h1>{title}</h1>
{body.strip()}
</main>
<footer><a href="{ui['privacy']}">{ui['privacy_title']}</a><a href="{ui['delete']}">{ui['delete_title']}</a><span>Scorp Software · {MAIL_LINK}</span></footer>
</body>
</html>
"""


def main():
    repo, ref = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "origin/master"
    show = lambda path: subprocess.run(["git", "-C", repo, "show", f"{ref}:{APP}{path}"], check=True, capture_output=True).stdout.decode("utf-8-sig")
    updated = date(*map(int, re.search(r"LastUpdated = new\((\d+), (\d+), (\d+)\)", show("Features/Info/PrivacyPolicyPage.xaml.cs")).groups()))
    for lang, ui in UI.items():
        other = UI["en" if lang == "fr" else "fr"]
        texts = {d.get("name"): d.findtext("value") for d in ET.fromstring(show("Resources/Strings/" + ui["file"])).iter("data")}
        body = f'<p class="date">{ui["updated"].format(updated.strftime(ui["date"]))}</p>\n' + policy_html(texts["PrivacyPolicyContent"])
        (HERE / ui["privacy"]).write_text(page(lang, ui["privacy_title"], body, other["privacy"]), encoding="utf-8")
        body = DELETE[lang].format(mail=MAIL_LINK, delete_label=texts["DeleteAccountAction"], erase_label=texts["ClearAllData"])
        (HERE / ui["delete"]).write_text(page(lang, ui["delete_title"], body, other["delete"]), encoding="utf-8")
    links = "".join(
        f'<h2 lang="{lang}">{"Français" if lang == "fr" else "English"}</h2>\n<p lang="{lang}">{ui["intro"]}</p>\n<ul lang="{lang}">\n<li><a href="{ui["privacy"]}">{ui["privacy_title"]}</a></li>\n<li><a href="{ui["delete"]}">{ui["delete_title"]}</a></li>\n</ul>\n'
        for lang, ui in UI.items())
    index = page("fr", "Archery Score", links, "privacy.html")
    index = re.sub(r'<a href="privacy.html" hreflang="en">English</a></header>', "</header>", index)
    index = re.sub(r"<footer>.*?<span>", "<footer><span>", index).replace("<title>Archery Score · Archery Score</title>", "<title>Archery Score</title>")
    (HERE / "index.html").write_text(index, encoding="utf-8")


main()
