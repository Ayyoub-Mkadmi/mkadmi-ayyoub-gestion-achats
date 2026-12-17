# SmartProcure Canvas

Le fichier SmartProcure.msapp a été construit par PAC 2.17.1. La solution SmartProcureCanvas a été importée dans le tenant, puis réexportée. Les octets du .msapp obtenu correspondent à ceux du fichier livré. Cette vérification concerne les sept écrans et leurs formules. La connexion au service doit encore être ajoutée.

Dans make.powerapps.com, choisir l’environnement par défaut, Applications → SmartProcure → Modifier. Sur un autre environnement, ouvrir SmartProcure.msapp dans Studio. Dans Données → Ajouter des données, sélectionner le connecteur SmartProcure, créer une connexion privée via la passerelle et conserver le nom SmartProcure dans les expressions. Exécuter le vérificateur et tester les deux premiers écrans. Liste.OnVisible initialise gPage à zéro et réinitialise ListeRecherche. Ne publier et partager qu’après test avec des comptes séparés.

## Reconstruction

Avec Python 3.10+, PyYAML et PAC 2.17.1 connecté, lancer Build.ps1 -Pac .\.tools\pac\pac.exe -Environment URL_DATAVERSE depuis la racine en précisant le chemin powerapps du script. Le connecteur doit exister. Le projet généré par canvas create utilise la disposition Experimental. Cette version dépréciée de PAC est nécessaire pour ce générateur. La solution de travail se trouve sous .tools/SmartProcureCanvas.zip.

## Saisie manuelle de secours

 Créer une application vierge téléphone dans la solution SmartProcure. Désactiver la mise à l’échelle et le verrouillage du rapport hauteur/largeur. Ajouter le connecteur SmartProcure décrit dans ../bridge. Créer sept écrans vides nommés Accueil, Liste, Edition, Detail, Validation, Achats et Suppression. Sur chaque écran utiliser Coller le code avec le YAML correspondant. Les expressions sont en syntaxe de création en-US. Si Studio refuse une version, créer le contrôle classique correspondant et reprendre les propriétés. Configurer Liste.OnVisible avec Set(gPage, 0); Reset(ListeRecherche).

Accueil.OnVisible
```
IfError(Set(gSession, SmartProcure.Browse()); ClearCollect(colDA, gSession.Rows); true, Notify("Échec de synchronisation. Actualisez avant de réessayer.", NotificationType.Error); false)
```
Edition.OnVisible
```
Reset(EditionVendorNo); Reset(EditionItemNo); Reset(EditionQty); Reset(EditionUnitCost); Reset(EditionPurpose)
```
Validation.OnVisible
```
Reset(ValidationReason)
```

Fixer App.StartScreen à Accueil. Tester aux formats 360×640 et tablette, en portrait. Si le clavier masque la saisie utiliser un écran défilable. Vérifier les signatures générées, en particulier le paramètre If-Match et les propriétés facultatives du corps PATCH. Accueil recharge les données. Après conflit revenir à Accueil et rouvrir la demande. L’affichage est conditionnel, le serveur vérifie indépendamment chaque action. Exécuter le vérificateur, enregistrer, publier dans le tenant de TP et télécharger une copie .msapp. Ne pas diffuser de captures avec comptes réels.
Pour réutiliser un export Studio de cette application, décompresser son projet avec pac canvas unpack --msapp SmartProcure.msapp --sources .tools/canvas --layout SourceCode, exécuter python powerapps/prepare.py (PyYAML) puis pac canvas pack --sources .tools/canvas --msapp .tools/SmartProcure.msapp --layout SourceCode. Conserver le fichier .msapr et les métadonnées de connexion issus de Studio. Un dossier Src isolé ne suffit pas à cette version du CLI.
