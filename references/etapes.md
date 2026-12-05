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

## Le squelette commun des chapitres 00 a 14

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
| 0 Inventaire | Qu'est-ce qui existe deja (dans le business, ses moissonneurs et chez le proprietaire) et que peut-on reprendre ? | outils open source manquants ; etat de l'art des pieces que le proprietaire n'a pas |
| 1 Bibliotheque | Quels depots GitHub reprendre, adapter ou desosser, chantier par chantier, et sous quelle licence ? | `scripts/github_inventaire.py` (au moins vingt requetes courtes de 1 a 3 mots, ou `topic:<sujet>`) ; deux ou trois recherches Perplexity sur les comparatifs d'outils et les licences |
| 2 Marche | Ou lancer, contre qui, pour qui, a quel prix ? | concurrents ; taille et prix par marche ; cibles ; reglementation du metier |
| 3 Cadre legal | Qu'a-t-on le droit d'envoyer, a qui, par quel canal, et que garder combien de temps ? | une recherche par groupe de pays ; pays d'envoi ; formulaires de contact et reseaux sociaux ; messagerie et SMS ; robots.txt et conditions des sites |
| 4 Offre | Comment trouver, selectionner et garder ceux qui fournissent le service ? | canaux par groupe de pays ; selection a grande echelle ; volumes et entonnoirs publies ; relances |
| 5 Partenaires d'offre | Quel partenaire alimente l'offre, que gagne-t-il, que lui offrir ? | attentes des partenaires ; argumentaire chiffre ; enrichissement avant contact ; sequences et delivrabilite ; annuaires officiels |
| 6 Demande | Qui paie, qui prescrit, comment les atteindre ? | une recherche par grand segment de clients ou de prescripteurs ; acquisition B2B de plateformes comparables |
| 7 Messagerie | Comment joindre chacun par le bon canal, tout recevoir dans une file et repondre sans rien laisser tomber ? | boites partagees open source ; agents navigateurs pour les formulaires ; API des messageries et des reseaux ; tri automatique ; hebergement |
| 8 Connaissances | Quel savoir de reference nourrit le contenu et les reponses, et a-t-on le droit de l'utiliser ? | une recherche par grande famille de sources ; licences ; RAG |
| 9 Contenu | Quoi publier, ou, a quel rythme, produit comment (texte, carrousel, video, voix) ? | usages des reseaux par marche ; formats qui marchent ; production video et voix par IA ; outils de planification |
| 10 SEO et IA | Comment etre trouve par Google et cite par les moteurs d'IA ? | mots cles reels ; regles de Google sur les pages en serie ; donnees structurees ; robots des moteurs d'IA ; mesure |
| 11 Publicite | Faut-il payer, ou, combien, et quand arreter ? | couts par reseau et par marche ; regles publicitaires du secteur ; mesure sans balise |
| 12 Agents | Quels agents font tourner l'entreprise, avec quelles boucles, quels garde-fous et quelles sondes ? | architectures multi-agents en production ; orchestration ; couts des modeles ; modes d'echec des boucles autonomes |
| 13 Pilotage | Que fait la machine seule, que tranche le gerant, comment le voit-il ? | tableaux de bord ; rituels ; budgets d'IA ; organisation qui grandit |
| 14 Feuille de route | Dans quel ordre tout faire, avec quels criteres de fin ? | methodes de feuille de route ; lancement des places de marche ; echecs comparables (pre-mortem) ; assurances et paiements |
| 15 Livre | Le tout, lisible par le proprietaire en une heure (synthese) et utilisable (decisions) | aucune recherche payante |
| 16 Edition | Le livre en Word et en PDF, beau et lisible | aucune recherche ; skill `dossier` s'il est installe |

## L'etape 15 : le livre

- Ecrire `livre/parties/synthese.md` (3 a 5 pages) : la these, les choix des chapitres qui comptent, les
  contradictions entre chapitres tranchees et dites, les dix premieres decisions.
- Ecrire `livre/parties/decisions.md` : toutes les decisions des chapitres, dedoublonnees, rangees par famille,
  avec qui tranche, la recommandation et le chantier qui attend. Son titre contient « Decisions a prendre ».
- Lancer `python3 scripts/assembler_livre.py` (lit `strategie.json`), puis `--controle` (sortie non nulle si
  le livre n'est pas a jour, s'il manque un chapitre ou les decisions, ou s'il contient un caractere interdit).
- La bibliographie est calculee, jamais ecrite a la main.

## L'etape 16 : l'edition

- Avec le skill `dossier` : partir du livre assemble, garder sa structure (chapitres, tableaux, annexes), produire
  `livre/edition/<nom>.docx` et `.pdf`, puis regarder les pages rendues (page de garde, sommaire, quelques pages
  de chaque chapitre, annexes) avant de conclure. Un livre de plusieurs centaines de pages se rend par parties
  si l'outil le demande ; l'assemblage final reste un seul fichier.
- Sans ce skill : le dire dans le journal, ne rien inventer, et laisser l'etape a un humain.

## L'etape 1 : la bibliotheque open source

- Requetes courtes (1 a 3 mots) ou `topic:<sujet>` : la recherche de GitHub exige tous les mots, une requete
  longue rend souvent zero resultat. Une requete par piece de l'architecture, plus les noms d'outils connus.
- Lire chaque depot garde avant de le juger : README, licence, date du dernier commit, issues ouvertes.
  `reprendre` = utilisable tel quel ; `adapter` = on en desosse une partie ; `inspirer` = idee ou architecture
  seulement ; `ecarter` = avec la raison dans usage (licence, abandon, hors sujet).
- AGPL et GPL ne sont pas exclues d'office : le chapitre dit ce qu'elles imposent pour un service en ligne.

## Les gabarits et exemples

- Gabarits de messages : un fichier par message, langue et variante dans le nom, variables entre accolades
  doubles, signature du gerant, un README qui dit l'ordre de la sequence et les regles du chapitre 2 qui
  s'appliquent. Aucun n'est envoye : ce sont des brouillons.
- Exemples de publications : un fichier par publication, reseau, format, texte complet, visuel decrit, source
  de chaque chiffre. Aucune personne reelle sans consentement ecrit.
