# Passerelle privée

L’API adapte OData V4 au connecteur Canvas. Elle transmet au serveur NAV fixe l’identité Windows propre à chaque connexion via NTLM. Aucun compte partagé avec droits d’achat. Ne jamais utiliser un mot de passe universitaire pour cette API. Prévoir des identités de laboratoire. La configuration suppose NTLM autorisé par le laboratoire et ne change pas la politique du domaine.

Dans PowerShell depuis la racine du dépôt, sur la machine NAV, préparer un environnement virtuel local avec Python 3.10+.

```powershell
python -m venv .tools/venv
.tools/venv/Scripts/python -m pip install -r bridge/requirements.txt
Copy-Item bridge/actors.example.json .tools/actors.json
$env:SP_ACTORS = "$PWD\.tools\actors.json"
$env:SP_NAV = "http://localhost:7048/DynamicsNAV110/ODataV4/Company('CRONUS%20UK%20Ltd.')/SPRequests"
.tools/venv/Scripts/python tests/test_bridge.py
.tools/venv/Scripts/python bridge/api.py
```

Avant démarrage remplacer les clés du fichier privé par les logins Windows de test en majuscules et les adresses par les boîtes de test autorisées. Les profils doivent correspondre à SP Actor. Reader dispose de la lecture seule. L’API écoute sur 127.0.0.1:5081 uniquement. Configurer un reverse proxy HTTPS interne (p. ex. IIS avec ARR, Enable proxy, règle URL Rewrite vers http://127.0.0.1:5081/{R:1} pour ^(.*)$). Certificat approuvé, transmettre Authorization, interdire les journaux d’en-têtes et limiter les accès à la passerelle locale. Utiliser seulement un réseau de laboratoire isolé. Ne jamais publier ce service directement sur Internet.

Installer et enregistrer une passerelle de données locale en mode standard dans le tenant de test. Adapter host dans une copie du Swagger au DNS interne du proxy. Dans Power Apps → Connecteurs personnalisés → Nouveau → Importer une définition OpenAPI, nom SmartProcure, cocher la passerelle locale, authentification de base. Créer une connexion individuelle par acteur. Tester Browse puis CreateDraft, Change et RemoveDraft. Si le tenant interdit la passerelle, le connecteur Premium ou la délégation des identités, demander un environnement de TP. La limite de 500 demandes est volontaire. Une pagination NAV déclenche une erreur plutôt qu’un total incomplet.

Les tests utilisent un double de NAV. Sur serveur réel vérifier en particulier ETag, statut Option, authentification, filtres et réponse POST avec représentation. Un conflit 412 impose une relecture. Ne jamais rejouer une création sans vérifier son résultat.
