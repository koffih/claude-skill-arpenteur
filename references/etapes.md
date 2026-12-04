# Les etapes, une par session

Chaque session fait une etape du plan, entiere, puis s'arrete. Une etape ne se coupe pas en deux sessions :
un chapitre a moitie ecrit ne passe pas le plancher, et la session suivante perdrait le fil.

## Le deroule d'une session

1. Lire `plan.md`, puis `AUTONOMOUS_PROGRESS.md` (section « Prochaine action logique »), puis `git log -5`.
2. Relire les chapitres deja ecrits dont l'etape depend (au minimum leurs sections « decisions » et
   « ce que le gerant tranche ») : un chapitre ne contredit pas un chapitre precedent sans le dire et le motiver.
3. **Constat** : lire le serveur en lecture seule (voir `lecons.md`), compter en SELECT, noter les chemins
   et les nombres avec leur date. Le constat dit ce qui existe, verifie, pas ce que la documentation promet.
4. **Recherches** : quatre a sept appels `scripts/perplexity.sh <NN> <slug> "<question>"`, en serie.
5. **Pages primaires** : relire les textes qui portent une regle ou un chiffre decisif (loi, politique d'une
   plateforme, document officiel). Une recherche resume ; une loi se cite dans son texte.
6. **Ecriture** du chapitre en morceaux dans un dossier de travail hors du depot (par exemple `/tmp/<projet>-sNN`),
   assemble a la fin dans `chapitres/NN-<slug>.md`, avec un sommaire en tete.
7. **Controles** : `python3 scripts/verifier.py` ; recherche des tirets interdits et des emoji dans tout ce qui
   a ete ecrit (gabarits et exemples compris) ; renvois internes « section x.y » tous presents ; controle HTTP
   des URL citees (une requete a la fois, codes notes en fin de chapitre : 403 de robots, 404 remplacees).
8. **Commit** de l'etape, puis **commit du journal** (tableau des etapes avec mots, URL, recherches, commit ;
   section « Fait » ; prochaine action logique ; problemes connus ; tests). Supprimer le dossier de travail.

## Le squelette commun des chapitres 00 a 12

1. Constat : ce qui existe, verifie, avec la date et la commande ou la table.
2. Recherche : une section par recherche, qui dit ce que disent les sources, avec leurs URL, et ce qui reste
   incertain.
3. Decisions proposees : tranchees et motivees, chacune assez precise pour devenir un chantier.
4. Automatisation : quel harnais existant (ou a ecrire), quel declencheur, quelle sonde prouve qu'il tourne.
5. Ce que le gerant tranche : liste numerotee, avec la recommandation.
6. Indicateurs : definition, source de la mesure, cible et horizon.
7. Risques : probabilite, effet, parade.
8. Sources : toutes les URL citees, rangees.

## Ce que chaque etape doit trouver

| Etape | Question a laquelle le chapitre repond | Recherches typiques |
|---|---|---|
| 0 Inventaire | Qu'est-ce qui existe deja (dans le business et chez le proprietaire) et que peut-on reprendre ? | outils open source manquants : ATS, CRM, sequences de courriel, verification d'adresses, planification sociale, helpdesk |
| 1 Marche | Ou lancer, contre qui, pour qui, a quel prix ? | concurrents ; taille et prix par marche ; cibles ; reglementation du metier |
| 2 Cadre legal | Qu'a-t-on le droit d'envoyer, a qui, et que garder combien de temps ? | une recherche par groupe de pays ; pays d'envoi ; messagerie et SMS ; donnees des candidats ou clients |
| 3 Offre | Comment trouver, selectionner et garder ceux qui fournissent le service ? | canaux par groupe de pays ; selection a grande echelle ; volumes et entonnoirs publies ; relances ; formations |
| 4 Partenaires d'offre | Quel partenaire alimente l'offre et que lui offrir ? | attentes des partenaires ; conventions et labels ; enrichissement avant contact ; sequences et delivrabilite ; annuaires officiels |
| 5 Demande | Qui paie, qui prescrit, comment les atteindre ? | une recherche par grand segment de clients ou de prescripteurs ; acquisition B2B de plateformes comparables |
| 6 Messagerie | Comment tout recevoir dans une file et repondre sans rien laisser tomber ? | boites partagees open source ; API des messageries ; tri automatique ; hebergement |
| 7 Connaissances | Quel savoir de reference nourrit le contenu et les reponses, et a-t-on le droit de l'utiliser ? | une recherche par grande famille de sources ; licences |
| 8 Contenu | Quoi publier, ou, a quel rythme, produit comment ? | usages des reseaux par marche ; formats qui marchent ; outils de planification |
| 9 SEO et IA | Comment etre trouve par Google et cite par les moteurs d'IA ? | mots cles reels ; regles de Google sur les pages en serie ; donnees structurees ; robots des moteurs d'IA ; mesure |
| 10 Publicite | Faut-il payer, ou, combien, et quand arreter ? | couts par reseau et par marche ; regles publicitaires du secteur ; mesure sans balise |
| 11 Pilotage | Que fait la machine seule, que tranche le gerant, comment le voit-il ? | tableaux de bord ; rituels ; budgets d'IA ; organisation qui grandit |
| 12 Feuille de route | Dans quel ordre tout faire, avec quels criteres de fin ? | methodes de feuille de route ; lancement des places de marche ; echecs comparables (pre-mortem) ; assurances et paiements |
| 13 Livre | Le tout, lisible par le proprietaire en une heure (synthese) et utilisable (decisions) | aucune recherche payante |

## L'etape 13 : le livre

- Ecrire `livre/parties/synthese.md` (3 a 5 pages) : la these, les choix des chapitres qui comptent, les
  contradictions entre chapitres tranchees et dites, les dix premieres decisions.
- Ecrire `livre/parties/decisions.md` : toutes les decisions des chapitres, dedoublonnees, rangees par famille,
  avec qui tranche, la recommandation et le chantier qui attend. Son titre contient « Decisions a prendre ».
- Lancer `python3 scripts/assembler_livre.py` (lit `strategie.json`), puis `--controle` (sortie non nulle si
  le livre n'est pas a jour, s'il manque un chapitre ou les decisions, ou s'il contient un caractere interdit).
- La bibliographie est calculee, jamais ecrite a la main.

## Les gabarits et exemples

- Gabarits de messages : un fichier par message, langue et variante dans le nom, variables entre accolades
  doubles, signature du gerant, un README qui dit l'ordre de la sequence et les regles du chapitre 2 qui
  s'appliquent. Aucun n'est envoye : ce sont des brouillons.
- Exemples de publications : un fichier par publication, reseau, format, texte complet, visuel decrit, source
  de chaque chiffre. Aucune personne reelle sans consentement ecrit.
