# Dev4Caustaza

Site vitrine de Dev4Caustaza (Tunisie), créateurs de **SUBUL Duo**, qui met en
relation des étudiants en informatique de Tunisie et du Maroc avec des
ingénieurs et des diplômés de master en informatique, vérifiés
([www.subul.uk](https://www.subul.uk)). En ligne sur
**[dev4caustaza.com](https://dev4caustaza.com)**.

![Page d'accueil de dev4caustaza.com](.github/readme/home-fr.png)

> **English** — Company site for Dev4Caustaza (Tunisia), the team behind
> SUBUL Duo, which connects computer science students in Tunisia and Morocco
> with verified engineers and master's graduates. Plain HTML, CSS and
> JavaScript with no build step, self-hosted fonts and no cookies, deployed
> to GitHub Pages on every push to `main`. English pages live in `en/`.

- `index.html` — page d'accueil : SUBUL Duo, à propos, équipe, technologie,
  formulaire de contact
- `confidentialite.html`, `conditions.html` — politique de confidentialité
  (avec la section cookies) et mentions légales
- `en/` — versions anglaises (`index.html`, `privacy.html`, `terms.html`)
- `blog/`, `en/blog/` — le blog SUBUL Duo, **généré** : ne pas modifier ces
  fichiers à la main (voir « Blog » plus bas)
- `fonts/` — polices Geist, Geist Mono et Instrument Serif hébergées sur le site
  (licence SIL OFL 1.1) : aucune page n'appelle de service tiers au chargement

Les pages légales sont des **projets** : elles portent la balise `noindex` et un
encadré « Projet en cours de relecture », et les mentions surlignées (`<mark>`)
restent à compléter. Après relecture par une personne au fait de la loi
organique n° 2004-63 : compléter les mentions, retirer l'encadré et la balise
`noindex`, puis ajouter les quatre pages à `sitemap.xml`.

Avant mise en ligne, personnaliser dans `index.html` et `en/index.html`
(bloc `CONFIGURATION` en bas de chaque fichier) :

- `WHATSAPP` et `EMAIL` — coordonnées de contact.
- `LEAD_ENDPOINT` — URL qui reçoit les messages du formulaire en JSON
  (Formspree, Make, webhook CRM…). Vide : le message s'ouvre dans WhatsApp.
- `CALENDAR_URL` — lien de prise de rendez-vous (Cal.com, Calendly…).
  Vide : le lien est masqué.

## Développement

Aucune dépendance ni étape de build : ouvrir les pages via un serveur local,
par exemple `python3 -m http.server`, puis http://localhost:8000. Chaque push
sur `main` publie le site via `.github/workflows/pages.yml`.

## Blog

Les articles s'écrivent dans `.github/blog/posts/`, en deux fichiers par
article : `<date>-<sujet>.fr.html` et `<date>-<sujet>.en.html`. Chaque fichier
commence par un en-tête (`slug`, `date`, `topic`, `title`, `description`),
suivi du corps en HTML simple (`p`, `h2`, `h3`, `ul`, `li`, `strong`, `a`).
Le format complet est décrit en tête de `.github/blog/build.py`.

Après avoir ajouté ou modifié un article, lancer depuis la racine :

```
python3 .github/blog/build.py
```

Le script (Python 3, sans dépendance) régénère `blog/`, `en/blog/` et les
entrées du blog dans `sitemap.xml`, puis s'arrête avec un message clair si un
article est incomplet. Committer les sources et les pages générées ensemble.
