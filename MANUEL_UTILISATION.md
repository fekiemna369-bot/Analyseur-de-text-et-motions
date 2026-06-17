# Manuel d'utilisation - Analyseur d'Emotions IA

## 1. Presentation
Cette application permet de:
- analyser les emotions presentes dans un texte en francais,
- generer un resume automatique du texte,
- importer du contenu depuis un collage, un fichier, ou un lien web.

Le projet repose sur:
- une interface web: index (1).html,
- un serveur local Python: serveur.py,
- un provider IA via OpenRouter (cle API au format sk-or-v1-...).

## 2. Prerequis
- Windows, macOS ou Linux
- Python 3.9+
- Connexion Internet (pour l'appel API OpenRouter)
- Une cle API OpenRouter valide

## 3. Fichiers du projet
- index (1).html: interface utilisateur (frontend)
- serveur.py: serveur local + appel API OpenRouter

## 4. Demarrage rapide
### Etape 1 - Ouvrir le dossier du projet
Placez-vous dans le dossier contenant index (1).html et serveur.py.

### Etape 2 - Lancer le serveur Python
Dans un terminal:

```powershell
python serveur.py
```

Vous devez voir un message indiquant que le serveur a demarre sur http://localhost:8000.

### Etape 3 - Ouvrir l'application
Dans votre navigateur, ouvrez:

http://localhost:8000

## 5. Configuration de la cle API
1. Dans la banniere en haut, entrez votre cle OpenRouter.
2. Le format attendu est: sk-or-v1-...
3. Cliquez sur "Valider la cle".
4. Si la validation reussit, le statut affiche que la cle est enregistree.

Important:
- Ne partagez jamais votre cle en public.
- Si une cle a ete exposee, revoquez-la puis regenerez-en une nouvelle.

## 6. Utiliser l'application
### Option A - Coller un texte
- Ouvrez l'onglet "Coller du texte".
- Collez votre texte (minimum 30 caracteres).
- Cliquez sur "Analyser le texte".

### Option B - Charger un fichier
- Ouvrez l'onglet "Charger un fichier".
- Importez un fichier .txt, .pdf, .doc, .docx ou .odt.
- Le texte est extrait dans la zone de texte.
- Cliquez sur "Analyser le texte".

### Option C - Importer depuis un lien
- Ouvrez l'onglet "Lien du site".
- Entrez l'URL d'une page contenant le texte.
- Cliquez sur "Importer depuis le lien".
- Cliquez sur "Analyser le texte".

## 7. Resultats affiches
L'application affiche:
- un resume du texte,
- les emotions detectees (joie, tristesse, peur, colere, surprise, confiance, anticipation),
- des statistiques (mots analyses, mots totaux, nombre d'emotions),
- une analyse generale de l'intensite emotionnelle.

## 8. Variables d'environnement utiles (optionnel)
Vous pouvez ajuster le comportement du serveur sans modifier le code:

- API_TIMEOUT_SECONDS: timeout reseau pour les appels API
- API_MAX_RETRIES: nombre maximum de tentatives
- API_RETRY_BASE_DELAY: delai de base avant retry
- API_RETRY_MAX_DELAY: delai maximum de retry
- SUMMARY_MAX_INPUT_WORDS: limite de mots envoyes au resume
- OPENROUTER_MODEL: modele OpenRouter utilise
- OPENROUTER_REFERRER: referer HTTP envoye a OpenRouter
- OPENROUTER_TITLE: nom de l'application envoye a OpenRouter

Exemple (PowerShell):

```powershell
$env:OPENROUTER_MODEL="openrouter/auto"
$env:API_MAX_RETRIES="5"
python serveur.py
```

## 9. Depannage
### Probleme: "Serveur hors ligne"
- Verifiez que serveur.py est lance.
- Verifiez l'URL: http://localhost:8000
- Redemarrez le serveur.

### Probleme: "Cle invalide"
- Verifiez le prefixe: sk-or-v1-
- Verifiez qu'il n'y a pas d'espace avant/apres la cle.

### Probleme: "OpenRouter indisponible"
Ca peut venir de:
- quota depasse,
- modele indisponible,
- erreur reseau temporaire,
- cle invalide/revoquee.

Actions conseillees:
1. Verifier la cle sur OpenRouter.
2. Reessayer quelques instants plus tard.
3. Changer OPENROUTER_MODEL (par exemple openrouter/auto).

### Probleme: anciennes modifications non prises en compte
Si vous avez plusieurs terminaux ouverts, il peut y avoir plusieurs serveurs Python actifs.
- Arretez tous les processus serveur.py,
- relancez une seule instance de python serveur.py.

## 10. Arreter l'application
Dans le terminal du serveur:
- Appuyez sur Ctrl+C.

## 11. Bonnes pratiques
- Conservez votre cle API dans un endroit securise.
- Evitez de versionner une cle dans le code source.
- Utilisez des textes clairs et suffisamment longs pour des resumes de qualite.

---

Manuel genere pour la version actuelle du projet (frontend HTML + backend Python local + OpenRouter).
