# Représentations de faible dimension des rythmes : état de l'art

Note de travail (2026-12-03). Question : comment représenter une mesure de batterie
(16 pas, une à trois parties, binaire) par un petit nombre de coordonnées, et où se
place notre modèle (oscillateurs, porte) parmi les approches connues.

Statut des références : **[v]** retrouvée par recherche web ce jour (titre, auteurs,
lieu) ; **[m]** citée de mémoire, classique, à vérifier avant toute publication.
Aucun article n'a été lu en entier pour cette note : les résumés viennent des pages
de présentation.

## 1. Le cadre commun

Toutes les méthodes s'écrivent comme un encodeur et un décodeur :

    code      c = f(x)          x : la mesure (N pas, 0/1), c : M nombres, M << N
    mesure    x̂ = g(c)

Elles diffèrent par trois choix :

- le **décodeur** : linéaire (x̂ = D c), linéaire puis non-linéarité (x̂ = step(D c − λ)
  ou sigmoïde), ou réseau profond ;
- la **contrainte sur le code** : peu de dimensions (M petit), parcimonie (beaucoup de
  dimensions, peu de non nulles), ou loi a priori (code gaussien) ;
- le **dictionnaire D** : fixé par une théorie (Fourier, ensembles réguliers) ou appris.

## 2. Dictionnaire fixé par une théorie

**Transformée de Fourier discrète des rythmes.** Le rythme est un vecteur de ℤ_N, ses
coefficients X[k] le décrivent ; le module mesure une « qualité » (régularité à k
événements), la phase une rotation. Un ensemble maximalement régulier maximise un
coefficient.
- Amiot, *Music through Fourier Space*, Springer, 2016 [v].
- Yust, travaux sur les rythmes cycliques de Reich et la régularité hors mètre [v].
- Milne et Dean, « Computational creation and morphing of multilevel rhythms by control
  of evenness », *Computer Music Journal* 40(1), 2016 ; logiciel XronoMorph (régularité
  et équilibre, liés aux premiers coefficients de Fourier) [v].
- Toussaint, *The Geometry of Musical Rhythm*, 2013 : rythmes euclidiens, distances [m,
  déjà dans les références du site].

Ce que ça donne : une représentation exacte (N nombres), lisible, mais pas compacte
tant qu'on garde tous les coefficients. La compacité vient de la sélection de
quelques coefficients, ce que ces travaux font à la main, pas par apprentissage.

**Descripteurs.** Quelques nombres calculés sur le motif : densité, syncope, équilibre,
régularité. Utilisés comme axes d'un espace.
- Gómez-Marín, Jordà, Herrera, « Drum rhythm spaces: from polyphonic similarity to
  generative maps », *J. New Music Research* 49(5), 2020 [v] : descripteurs choisis
  pour reproduire des jugements de similarité, puis carte 2D.

Limite : le décodeur n'existe pas (on ne revient pas des descripteurs au motif), il
faut interpoler entre motifs connus.

## 3. Espaces construits sur la perception

**Positionnement multidimensionnel (MDS).** On part de jugements de similarité entre
rythmes, on cherche des points dont les distances les reproduisent.
- Gabrielsson, « Similarity ratings and dimension analyses of auditory rhythm
  patterns », *Scandinavian J. Psychology*, 1973 [v, pagination à vérifier].
- Gómez-Marín et al. 2018 (CMMR) et 2020, qui reprennent ces espaces [v].

Ce que ça donne : deux ou trois dimensions interprétables (densité, syncope, …).
Limite : peu de motifs, pas de décodeur, dépend des auditeurs.

## 4. Dictionnaire linéaire appris

**Analyse en composantes principales (PCA).** D est orthogonal, appris, x̂ = D c.
C'est le meilleur décodeur linéaire au sens des moindres carrés ; un autoencodeur
linéaire retrouve le même sous-espace (Baldi et Hornik, 1989 [m]).
- Ellis et Arroyo, « Eigenrhythms: drum pattern basis sets for classification and
  generation », ISMIR 2004 [v] : 100 motifs de batterie alignés, trois voix, PCA ;
  les motifs de base se combinent pour approcher et interpoler ; ils essaient aussi
  LDA, ICA et NMF. Classification de genre faible (environ 20 % sur 10 genres).

**Factorisation en matrices non négatives (NMF).** D et c positifs : les atomes sont
des morceaux de motifs qui s'ajoutent (Lee et Seung, 1999 [m]). Sur les rythmes
symboliques, je n'ai trouvé qu'Ellis et Arroyo ; la NMF sert surtout sur l'audio
(transcription de batterie).

**Codage parcimonieux et apprentissage de dictionnaire.** Plus d'atomes que de
dimensions, peu d'atomes actifs par exemple (Olshausen et Field, 1996 [m]). Je n'ai
pas trouvé d'application aux motifs de batterie symboliques.

Limite commune pour nos données : le décodeur linéaire rend des nombres réels, alors
que la mesure est binaire. L'erreur quadratique n'est pas la bonne mesure.

## 5. Décodeur linéaire suivi d'une non-linéarité (données binaires)

**PCA logistique / PCA pour familles exponentielles.** logit P(x[n] = 1) = (D c)[n] :
la factorisation porte sur le paramètre naturel, le coût est l'entropie croisée.
- Collins, Dasgupta, Schapire, « A generalization of principal components analysis to
  the exponential family », NIPS 2001 [v].
- Landgraf et Lee, « Dimensionality reduction for binary data through the projection
  of natural parameters » (arXiv 1510.06112) [v] : variante où le code est linéaire
  en la donnée, donc utilisable sur des données nouvelles sans réoptimiser.

Je n'ai trouvé aucun travail appliquant ces méthodes aux rythmes. **C'est exactement la
forme de notre modèle** : x[n] = step(Σ c_m d_m[n] − λ), avec des atomes d_m
sinusoïdaux. Notre modèle est une PCA logistique à dictionnaire de Fourier, et la
projection de Toussaint en est le cas à un atome.

## 6. Autoencodeurs profonds

**Autoencodeur variationnel (VAE).** Encodeur et décodeur sont des réseaux ; le code
suit une loi gaussienne, ce qui permet d'interpoler et de tirer des motifs nouveaux
(Kingma et Welling, 2014 [m]).
- Roberts, Engel, Raffel, Hawthorne, Eck, « A hierarchical latent vector model for
  learning long-term structure in music » (MusicVAE), ICML 2018 [v].
- Gillick, Roberts, Engel, Eck, Bamman, « Learning to groove with inverse sequence
  transformations » (GrooVAE, et le Groove MIDI Dataset que nous utilisons),
  ICML 2019, PMLR 97:2269-2279 [v].
- Vigliensoni, McCallum, Maestre, Fiebrink, « R-VAE: live latent space drum rhythm
  generation from minimal-size datasets », *J. Creative Music Systems*, 2022 [v] :
  petits corpus, espace latent joué en direct.
- Tikhonov et Yamshchikov, « Drum beats and where to find them: sampling drum patterns
  from a latent space » (arXiv 2007.06284), 2020 [v] : VAE comparé à un autoencodeur
  à interpolation contrainte (ACAI), jugé meilleur.
- Pati et Lerch : régularisation pour qu'un axe du code suive un attribut (complexité
  rythmique) [v, par citation indirecte].

Ce que ça donne : les meilleures reconstructions et interpolations, avec timing et
vélocité. Limites : codes de 2 à 256 dimensions sans signification propre, des
dizaines de milliers de poids, et, dans ce que j'ai vu, pas de comparaison à une PCA
ni de mesure en bits sur motifs binaires.

## 7. Tableau de synthèse

| famille | décodeur | code | dictionnaire | lisible | adapté au binaire | travaux sur rythmes |
|---|---|---|---|---|---|---|
| Fourier, ℳ_K | linéaire | N coefficients | fixé | oui | non (réels) | Amiot, Yust, Milne, Toussaint |
| descripteurs, MDS | aucun | 2 à 5 | fixé | oui | sans objet | Gabrielsson, Gómez-Marín |
| PCA | linéaire | M petit | appris | moyen | non | Ellis et Arroyo |
| NMF, codage parcimonieux | linéaire | parcimonieux | appris | assez | non | Ellis et Arroyo (NMF) |
| PCA logistique | linéaire + sigmoïde | M petit | appris | moyen | oui | aucun trouvé |
| VAE | réseau | M petit, gaussien | appris | non | oui | MusicVAE, GrooVAE, R-VAE |
| **notre modèle** | linéaire + échelon | parcimonieux | Fourier, ou appris | oui | oui | — |

## 8. Ce que cela dit de notre approche

1. **Elle a une place nette** : décodeur linéaire plus échelon (ligne « PCA logistique »),
   avec un dictionnaire imposé par la théorie (ligne « Fourier »). Je n'ai pas trouvé
   cette combinaison appliquée aux rythmes ; ce n'est pas une preuve d'absence.
2. **Les comparaisons à faire sont classiques** et manquent dans la littérature vue :
   à nombre égal de coordonnées M, sur des pièces non vues, en bits (code + erreurs),
   comparer
   - PCA (Ellis et Arroyo),
   - PCA logistique à dictionnaire appris (Collins et al.),
   - le même décodeur avec dictionnaire de Fourier (nous),
   - le même avec dictionnaire des ensembles réguliers ℳ_K et leurs rotations,
   - un VAE petit, comme plancher.
3. **La question scientifique** devient : le dictionnaire appris par la PCA logistique
   ressemble-t-il aux sinusoïdes ? Si oui, la théorie (grille, régularité) est retrouvée
   par les données, comme les fréquences libres revenues sur la grille. Sinon, on
   apprend par quoi les remplacer.
4. **Piège connu de nos essais** : un dictionnaire riche reconstruit aussi le hasard.
   Toute comparaison doit inclure des motifs aléatoires de même nombre d'événements.

## Sources (pages consultées)

- https://www.ee.columbia.edu/~dpwe/pubs/tr04-eigenrhythm.pdf · https://archives.ismir.net/ismir2004/paper/000247.pdf
- https://repositori.upf.edu/handle/10230/46029
- https://link.springer.com/article/10.3758/BF03210488 (cite Gabrielsson 1973)
- https://researchers.westernsydney.edu.au/en/publications/computational-creation-and-morphing-of-multi-level-rhythms-by-con/ · https://nime.org/proc/milne2016
- https://mtosmt.org/issues/mto.17.23.3/mto.17.23.3.yust.php · https://people.bu.edu/jyust/irregularReichJMTfinal.pdf
- https://arxiv.org/abs/1510.06112 · https://cran.r-project.org/web/packages/logisticPCA/vignettes/logisticPCA.html
- https://arxiv.org/abs/1803.05428 · https://proceedings.mlr.press/v97/gillick19a.html · https://magenta.tensorflow.org/groovae
- https://ualresearchonline.arts.ac.uk/id/eprint/18816/ · https://arxiv.org/abs/2007.06284

## 9. Résultat de la comparaison (2026-12-03, `representations.py`, un seul entraînement)

Groove MIDI Dataset, 10 591 mesures pour apprendre, 9 825 mesures de pièces non vues ; mesure = 48 pas
(grosse caisse, caisse claire, charleston). Bits par mesure, musique / mesures mélangées (chaque partie garde
son nombre d'événements). Sans code (mesure moyenne) : 38,9 / 47,4.

| M | PCA | logistique apprise | Fourier | ensembles réguliers | réseau profond |
|---|---|---|---|---|---|
| 2 | 31,9 / 45,5 | 30,0 / 44,6 | 34,4 / 44,2 | 33,1 / 42,8 | 27,8 / 48,4 |
| 4 | 26,6 / 39,9 | 25,6 / 40,0 | 31,8 / 42,6 | 27,4 / 38,7 | 24,2 / 47,8 |
| 8 | 21,2 / 33,4 | 19,5 / 36,2 | 27,0 / 39,8 | 21,1 / 34,3 | 17,6 / 41,5 |
| 16 | 14,0 / 26,8 | 10,8 / 30,1 | 19,6 / 33,1 | 13,4 / 27,4 | 8,6 / 33,5 |

- Le dictionnaire de sinusoïdes est le moins bon à taille égale (une sinusoïde de phase libre coûte deux atomes).
- Les ensembles réguliers ℳ_K, dictionnaire fixé, font jeu égal avec la PCA apprise.
- Le dictionnaire appris (logistique) gagne 1,6 bit à M = 8 et 2,6 à M = 16 sur les ℳ_K ; le réseau profond encore 2.
- Les atomes appris ne sont pas des sinusoïdes : une seule sinusoïde d'une seule partie porte 20 à 50 % de leur énergie.
- Atomes choisis en premier : charleston ℳ_8, caisse claire ℳ_8 décalé, charleston ℳ_4, caisse claire ℳ_2 (pas 4 et 12),
  grosse caisse ℳ_4 ; en Fourier k = 4, 8, 6, puis 2. Le mètre binaire domine ; k = 5 n'arrive qu'en 13e position.
- Le coût du code (M réels) n'est pas compté ; à refaire avec plusieurs graines avant toute conclusion fine.

## 10. Union d'ensembles réguliers, coût en bits complet (2026-12-03, `unions.py`, `unions_piece.py`)

Code d'une partie : m atomes, leur union, puis un canal de bruit (événements retirés, événements ajoutés selon le poids
métrique du pas). Tout est payé : nombre d'atomes, atomes, écarts. Bits par mesure sur pièces non vues (48 = brut).

Atomes choisis à chaque mesure :

| dictionnaire | bits | mesures mélangées | mesures exactes |
|---|---|---|---|
| aucun atome (canal seul) | 39,1 | 46,9 | 5 % |
| horloges (K divise 16), jusqu'à 3 | 34,2 | 48,7 | 34 % |
| ensembles réguliers, 1 atome | 35,2 | 48,6 | 27 % |
| ensembles réguliers, jusqu'à 2 | 33,7 | 48,9 | 32 % |
| motifs les plus fréquents (appris), 1 atome | 33,2 | 52,2 | 43 % |

Atomes choisis une fois par pièce (chaque mesure est une copie bruitée) :

| dictionnaire | bits | pas permutés | atomes par partie |
|---|---|---|---|
| aucun atome | 39,1 | 46,4 | 0 |
| horloges, jusqu'à 3 | 27,6 | 31,4 | 1,3 à 1,8 |
| ensembles réguliers, 1 atome | 30,9 | 37,1 | 0,8 à 0,9 |
| ensembles réguliers, jusqu'à 4 | 27,8 | 30,4 | 1,3 à 1,6 |
| liste des positions, jusqu'à 12 | 27,4 | 28,3 | 3,2 à 5,3 |

- Par mesure, aucun code statique ne descend sous 33 bits : la mesure isolée n'est pas le bon niveau.
- Par pièce, on gagne 11 bits, mais la forme du dictionnaire ne compte presque pas en bits : lister les positions fait aussi bien.
- Les ensembles réguliers décrivent la pièce avec 1,3 à 1,6 atome par partie au lieu de 3 à 5 positions, et ils sont
  sélectifs (2,6 bits de plus sur des pas permutés, contre 0,9 pour la liste).
- Le troisième atome n'est presque jamais utile. La ligne « positions » par mesure de `unions.py` est un artefact de l'ajustement, à ignorer.
