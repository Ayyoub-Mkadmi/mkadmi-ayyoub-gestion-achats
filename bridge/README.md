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


## Configuration du poste de TP

Pour le poste déjà installé, utiliser le script Start-Demo.ps1 à la place des commandes précédentes. Ne pas écraser .tools/actors.json. La passerelle standard et le service Python doivent se trouver sur le même PC. Le service écoute exclusivement sur 127.0.0.1:5081. Le connecteur du tenant utilise http://localhost:5081/ avec capacité gateway et authentification Basic. Ce segment HTTP reste sur la boucle locale. Tout déploiement sur plusieurs machines exige un accès privé HTTPS et une adaptation de la configuration. Ne pas exposer les ports NAV ni ouvrir 5081 au réseau.

1. Avant toute mise en service contrôler les identifiants Windows de test dans .tools/actors.json et leur correspondance avec SP Actor. Les adresses .invalid servent uniquement à la recette locale.
2. Ouvrir Power Apps dans l’environnement par défaut. Dans Connexions → Nouvelle connexion → SmartProcure, choisir Basic et la passerelle de ce PC. Utiliser le compte Windows de TP autorisé dans NAV. Ne pas utiliser un code PIN, la clé de récupération ou les identifiants Office 365 comme substituts. Aucune connexion d’administration ne doit être partagée.
3. Dans le connecteur, onglet Tester, choisir la connexion et exécuter Browse. Contrôler Role, les lignes visibles et les versions avant les opérations d’écriture. Le point d’entrée GET / refuse les requêtes anonymes avec 401. Il interroge NAV avant de répondre à une requête authentifiée. Un 403 peut indiquer un profil absent. Un 412 impose une relecture et un 413 signale une page incomplète ou plus de 500 demandes.
4. Dans Studio ajouter la source SmartProcure et vérifier que le rôle correspond à la connexion. Ne pas partager une application qui donne implicitement les droits d’un autre compte. Les tests avec des identités distinctes sont indispensables.

## Reproduire la configuration du connecteur

Sur un autre poste, installer le module Microsoft.PowerApps.PowerShell et enregistrer la passerelle standard. Créer d’abord le connecteur SmartProcure à partir du Swagger de powerapps et du fichier apiProperties.json. Le Swagger contient volontairement une adresse .invalid. Le script de liaison applique l’URL locale au connecteur existant via l’API maker. Il nécessite une authentification interactive, sans mot de passe dans le script.

```powershell
.\powerapps\Configure-Gateway.ps1 -GatewayName NOM_PASSERELLE -EnvironmentName ID_ENVIRONNEMENT -Apply
```

Omettre -Apply pour contrôler la configuration sans la modifier. Le script vérifie que la passerelle est visible, mais le choix de la passerelle auprès du service cloud s’effectue lors de la création de la connexion individuelle. Après une modification du connecteur par PAC, vérifier à nouveau la capacité gateway avant de tester.

## Diagnostic des erreurs 401

Le service journalise en sortie standard la date UTC, le nom de l’opération, le code HTTP et l’étape. Il n’enregistre ni l’en-tête Authorization ni les paramètres de connexion. Dans la réponse JSON, lire stage.

- missing_basic indique un appel sans en-tête Authorization. Une première requête de ce type peut précéder la négociation normale.
- invalid_basic indique un schéma différent ou des champs vides.
- nav_authentication indique que la requête a atteint NAV et que le serveur a renvoyé 401. Cela ne distingue pas un problème de mot de passe d’une incompatibilité de négociation NTLM.

Le statut Connected valide la présence de la connexion Power Apps. Le contrôle de bout en bout exige un appel Browse réussi. Ne jamais transmettre les en-têtes complets ni le contenu de la connexion.

## Démonstration employé avec la session Windows

Cette option est réservée à un poste individuel de laboratoire. La session Windows doit déjà lire ses demandes dans CRONUS UK Ltd. et correspondre au profil Employee. Toute personne utilisant cette connexion peut consulter les demandes de cet employé, créer, modifier, supprimer et soumettre ses brouillons. Ne pas partager la connexion ni la réutiliser pour les flux de supervision.

Depuis la racine du dépôt, après installation des dépendances, lancer dans une nouvelle console Windows PowerShell.

~~~powershell
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File .\bridge\Start-EmployeeDemo.ps1
~~~

Le lanceur redémarre le pont local identifié par son fichier de processus. Fermer au préalable tout pont lancé manuellement. Le lanceur vérifie le rôle et les propriétaires des lignes retournées par Browse. Une fenêtre permet ensuite de copier le mot de passe aléatoire. Le pont conserve uniquement son empreinte en mémoire et utilise la session Windows pour accéder à NAV. Aucun compte Windows ou NAV supplémentaire n’est créé.

Dans Power Apps, créer une connexion SmartProcure avec Basic, le nom SP-DEMO et le mot de passe temporaire. Sélectionner la passerelle locale, vider le presse-papiers après collage et tester Browse avec cette connexion. Vérifier le code 200, le rôle Employee et les demandes affichées avant de connecter le canevas. Le diagnostic demo_denied indique un accès temporaire absent, expiré ou incorrect.

Fermer la fenêtre laisse le pont actif. Après deux heures, relancer le script puis actualiser les identifiants dans Power Apps ou créer une nouvelle connexion. Pour révoquer immédiatement l’accès en arrêtant le pont, exécuter la première commande ci-dessous. La seconde relance le service normal sans accès temporaire.

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\bridge\Start-EmployeeDemo.ps1 -StopOnly
.\bridge\Start-Demo.ps1
~~~
