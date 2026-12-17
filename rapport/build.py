"""Run from repository root with reportlab and python-pptx installed."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path
from PIL import Image

pages=[
("SmartProcure","Gestion des demandes d’achat et automatisation du circuit d’approbation","Projet individuel ERP   /   Ayyoub Mkadmi   /   2026",
"""Le projet relie une demande interne à la commande fournisseur et à la réception. Le suivi porte sur trois décisions distinctes. Qui exprime le besoin ? Qui autorise la dépense ? Qui confirme la livraison ?
La version de laboratoire utilise Dynamics NAV 2018 UK et CRONUS. La recette couvre le brouillon, la soumission et, sur une société isolée, le refus, la commande et la réception. La connexion des composants cloud et la recette des achats avec trois identités restent ouvertes.""",None),
("01    Besoin métier","Une demande doit rester traçable","Un article, un fournisseur, une justification et une décision.",
"""Dans le cas fictif de l’atelier Atlas, une demande transmise par courriel peut être commandée deux fois ou être considérée à tort comme livrée. Une référence unique permet de retrouver le besoin d’origine et le responsable de la décision.
L’employé saisit le besoin en devise locale, hors taxes. Un responsable distinct l’approuve ou justifie son refus. L’acheteur reprend les quantités approuvées dans une commande. La réception demeure dans le processus standard de NAV.
Le périmètre couvre une ligne par demande et l’unité d’achat par défaut. Les devises étrangères, les remises négociées et le paiement ne sont pas couverts. Cette limite simplifie le rapprochement des montants et des quantités.""",None),
("02    Processus","La validation précède la commande","Employé  →  Responsable  →  Acheteur",
"""Brouillon. Seul le propriétaire peut corriger ou supprimer la demande. Un numéro DA est attribué à la création. Le montant correspond à la quantité multipliée par le prix, arrondie au centime.
En attente. La soumission vérifie les références, les blocages et le montant. L’échéance tombe deux jours calendaires après la soumission. Les données commerciales sont alors figées.
Décision. Un refus motivé termine le circuit. L’accord autorise l’acheteur à créer une commande standard avec la référence de la demande.
Réception. L’acheteur comptabilise les livraisons dans NAV. La clôture vérifie le cumul des lignes de réception pour la commande, sa ligne et son article. Une réception partielle doit laisser la demande ouverte.""",None),
("03    Architecture","NAV conserve les règles métier","Canvas et flux  →  Passerelle  →  API privée  →  NAV",
"""Le connecteur décrit quatre opérations. Browse retourne la liste filtrée et le rôle. CreateDraft saisit le besoin. Change transmet les mises à jour avec l’ETag de la dernière lecture. RemoveDraft demande la suppression du brouillon.
La passerelle locale et l’API résident sur le même poste. L’API écoute uniquement sur 127.0.0.1. Celle-ci traduit les appels vers OData V4 avec l’identité Windows de test. NAV applique ses propres validations dans les déclencheurs de table. La page SPRequests est aussi publiée en SOAP pour les clients compatibles.
L’API limite les propriétés modifiables et refuse un ETag périmé. Le filtrage de lecture de l’API doit être complété par les filtres de sécurité NAV, car un accès direct au service publié ne passe pas par cette API. Les secrets ne font pas partie du dépôt.""",None),
("04    Objets NAV","Le besoin entre dans CRONUS","Deux tables, deux pages, un codeunit métier et un état.",
"""La page 50100 présente les demandes. La page 50101 associe les identités aux rôles. SP Rules contrôle les transitions et prépare les tables standard 38 et 39. Le numéro de commande est mémorisé pour retrouver les réceptions.
Le client a refusé les opérations d’import et d’export de texte C/AL. La variante AL installée a été compilée avec les symboles NAV 11. Les sources C/AL restent à compiler sous licence adaptée.""","nav"),
("05    Interface","Sept écrans pour trois rôles","Accueil, liste, détail, édition, suppression, validation et achats.",
"""L’accueil doit charger le rôle et les demandes accessibles. Les indicateurs affichent le montant hors refus et le nombre de décisions attendues. L’édition sépare fournisseur, article, quantité, coût et justification. La suppression passe par un écran de confirmation.
La validation affiche le numéro et le montant. Le bouton de refus exige une motivation. L’écran Achats propose la commande puis le contrôle de réception. Les boutons sont conditionnels. Les contrôles de sécurité demeurent dans NAV et dans l’API.
Le paquet de 53 contrôles a été importé dans le tenant puis réexporté à l’identique. La liste filtre les demandes par numéro, article, état ou motif et affiche cinq résultats par page. Il reste à connecter la source dans Studio, valider les formules et tester le tactile.""",None),
("06    Automatisation","Trois flux suivent les décisions","Approbation, notification et relance quotidienne.",
"""Approval sélectionne les demandes en attente et sollicite le responsable. La version de la ligne accompagne la décision. Une décision prise dans Canvas pendant l’attente doit provoquer un conflit et une vérification.
Decision observe les états et informe le demandeur. Reminder sélectionne les échéances dépassées. Le journal SharePoint utilise une clé par événement, avec le jour de relance le cas échéant.
Les trois flux ont été importés puis vérifiés à l’arrêt. Chacun comprend une boucle, un compteur et une branche de traitement des échecs. Un incident entre l’envoi et l’inscription au journal peut entraîner un doublon. Un état très bref peut échapper à la lecture périodique. Ces limites restent à mesurer pendant la recette cloud.""",None),
("07    Recette NAV","Le serveur refuse les raccourcis","Une demande en attente pour 250 en devise locale.",
"""La lecture OData V4 et le chargement du contrat SOAP ont retourné HTTP 200. Un brouillon de deux articles à 125 a été créé. Après correction à trois unités, NAV a recalculé 375. Le brouillon a ensuite été supprimé.
La demande DA000002 a servi au contrôle des transitions. NAV a refusé le passage direct de Draft à Approved, accepté PendingApproval puis rejeté la décision du profil employé. La capture montre le report 50100 exécuté après ce test.
Dix-sept tests Python couvrent les contrôles de structure et l’API avec un double de NAV. La matrice de 144 combinaisons ne remplace pas une recette avec trois comptes distincts.""","report"),
("08    Réception","Deux livraisons pour une commande","SP QA   /   Commande 106024   /   Montant HT de 250",
"""Dans la copie SP QA, le codeunit de test a simulé les profils sous un seul compte. Le scénario de refus a conservé un motif. La demande QA-ACHAT approuvée a généré une commande de deux unités de l’article 1000.
La première réception 107037 a laissé une unité à recevoir. NAV a refusé la clôture. Après la réception 107038, OData a confirmé Completed. Les unités reçues ne sont pas facturées. Aucun achat QA-ACHAT n’a été enregistré dans CRONUS UK Ltd.""","reception"),
("09    Pilotage","Les engagements atteignent 480","Six exemples fictifs importés dans Power BI Desktop.",
"""Les commandes ouvertes représentent 300 et les demandes terminées 180. Leur somme donne 480 engagés. Le montant en attente est de 240. Une demande est hors délai au 17 décembre 2026. Sur quatre décisions, un refus donne 25 %.
Ces chiffres proviennent du CSV pédagogique. Ils diffèrent donc de l’état NAV local. Les cartes ont été contrôlées après actualisation du modèle typé dans Power BI Desktop.""","powerbi"),
("10    Conclusion","Conditions de la démonstration complète","Une recette multi-utilisateur reste indispensable.",
"""Les tests locaux couvrent les services, les demandes et les écritures de réception. L’API a également été exercée sur NAV avec l’identité Windows du poste. Les trois flux et l’application figurent dans le tenant. Leur exécution intégrée reste à démontrer.
La compilation C/AL reste à vérifier avec une licence adaptée. Le module Microsoft.PowerApps.PowerShell confirme un environnement par défaut et les autorisations de création d’applications, de flux, de connecteurs personnalisés et de passerelles. La restriction concerne la création d’un nouvel environnement Developer. La passerelle est enregistrée et le connecteur configuré. Il reste à valider les connexions individuelles dans le cloud.
La recette finale doit lier les connexions de test, confirmer la séparation des rôles, rejouer la réception avec un acheteur distinct et provoquer un échec de flux contrôlé. Les captures des exécutions et la vidéo doivent être produits à partir de cette exécution. Les procédures et quatorze cas de recette sont fournis dans le dépôt.""",None)]
navy='#102F48';teal='#08756F';mist='#EAF5F4'
pdf=Canvas('rapport/SmartProcure.pdf',pagesize=A4)
pdf.setTitle('SmartProcure | Rapport de projet ERP')
pdf.setAuthor('Ayyoub Mkadmi')
deck=Presentation()
deck.slide_width=Inches(13.333)
deck.slide_height=Inches(7.5)
def text(slide,s,x,y,w,h,size,color,bold=False):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=box.text_frame
    tf.word_wrap=True
    p=tf.paragraphs[0]
    p.text=s
    p.font.name='Calibri'
    p.font.size=Pt(size)
    p.font.bold=bold
    p.font.color.rgb=RGBColor.from_string(color[1:])
def block(slide,x,y,w,h,color):
    shape=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb=RGBColor.from_string(color[1:])
    shape.line.fill.background()
def line(s,x,y,size,color,bold=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    pdf.drawString(x,y,s.replace('→','>'))
for index,(section,title,lead,body,im) in enumerate(pages):
    pdf.setFillColor(HexColor(navy))
    pdf.rect(0,731,596,112,fill=1,stroke=0)
    line('SMARTPROCURE      /      ERP     2026',45,803,10,'#8FE4D5',True)
    line(section,45,758,24,'#FFFFFF',True)
    y=689
    for row in simpleSplit(title,'Helvetica-Bold',21,500):
        line(row,45,y,21,navy,True);y-=26
    y-=7
    for row in simpleSplit(lead,'Helvetica-Bold',12,500):
        line(row,45,y,12,teal,True);y-=17
    y-=17
    for para in body.splitlines():
        for row in simpleSplit(para,'Helvetica',11.5,502):
            line(row,45,y,11.5,navy);y-=16
        y-=11
    if im:
        path='docs/'+im+'.png'
        iw,ih=Image.open(path).size
        scale=min(495/iw,(y-80)/ih,1)
        pdf.drawImage(path,45,y-ih*scale,iw*scale,ih*scale)
    else:
        pdf.setFillColor(HexColor(mist))
        pdf.roundRect(45,110,505,94,8,fill=1,stroke=0)
        line('REPÈRE TECHNIQUE',60,173,10,teal,True)
        for k,row in enumerate(simpleSplit(['Dossier individuel   /   Dynamics NAV 2018 UK   /   Power Platform','docs/conception.md   /   fonctions F1 à F6','docs/guide.md   /   scénarios T01 à T14','bridge/api.py   /   powerapps/SmartProcure.swagger.json','','powerapps/   /   sources YAML et formules Power Fx','powerautomate/   /   Approval, Decision, Reminder','','','','README.md   /   installation, preuves et limites'][index],'Helvetica',12,465)):
            line(row,60,146-k*16,12,navy)
    line('Ayyoub Mkadmi     /     Projet individuel ERP',45,40,10,teal)
    line('%02d   /   11'%(index+1),492,40,10,navy)
    pdf.showPage()
    slide=deck.slides.add_slide(deck.slide_layouts[6])
    block(slide,0,0,13.333,7.5,navy if not index else '#FFFFFF')
    block(slide,0,0,0.16,7.5,teal)
    text(slide,section.upper(),0.6,0.28,12,0.4,15,teal if index else '#8FE4D5',True)
    text(slide,title,0.6,0.83 if index else 1.7,12.2,2.4 if not index else 0.9,31 if index else 39,navy if index else '#FFFFFF',True)
    text(slide,lead,0.6,1.65 if index else 4.65,12,0.75,19,teal if index else '#8FE4D5')
    if im:
        scale=min(7.55/iw,4.4/ih)
        slide.shapes.add_picture(path,Inches(0.7),Inches(2.55),width=Inches(scale*iw))
        side={'reception':'Réceptions 107037 et 107038. La clôture a été bloquée après la première unité puis acceptée après la seconde. Rôles simulés dans SP QA.','nav':'Page 50100 avant la première saisie. La série SP-REQ attribue les références DA.','report':'DA000002 est en attente. Le passage direct à Approved et la décision par l’employé ont été refusés.','powerbi':'300 en commande + 180 terminés. Un refus sur quatre décisions. Source indépendante de la base NAV.'}
        text(slide,side[im],8.6,2.65,4,3.8,21,navy)
    elif index:
        bullets={1:['Éviter les doublons','Identifier le décideur','Prouver la réception'],2:['Saisir et soumettre','Approuver ou motiver le refus','Commander et réceptionner'],3:['Contrôler l’identité Windows','Vérifier la version ETag','Appliquer les règles NAV'],5:['Consulter ses demandes','Corriger le brouillon','Décider selon son rôle'],6:['Solliciter le responsable','Informer le demandeur','Relancer après deux jours'],10:['Compiler le C/AL en laboratoire','Lier les connexions du tenant','Tester la réception en deux fois']}[index]
        for k,b in enumerate(bullets):
            block(slide,0.7+k*4.05,2.85,3.75,2.65,mist)
            text(slide,'0'+str(k+1),0.95+k*4.05,3.08,3.3,0.55,18,teal,True)
            text(slide,b,0.95+k*4.05,3.78,3.2,1.5,22,navy,True)
    text(slide,'SMARTPROCURE     /     AYYOUB MKADMI                                            %02d   /   11'%(index+1),0.6,7.03,12,0.32,11,teal if index else '#8FE4D5')
    slide.notes_slide.notes_text_frame.text=body
pdf.save()
deck.save('presentation/SmartProcure.pptx')
