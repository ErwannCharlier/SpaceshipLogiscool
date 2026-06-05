# Cours 4 - Orbes, bonus et affichage dans Unity

Bienvenue dans le cours 4.


Aujourd'hui, on va ajouter une nouvelle mecanique tres simple :

- des **orbes** apparaissent dans le monde
- quand on tire dessus, elles disparaissent
- elles donnent un **bonus**
- Unity doit les afficher avec une **couleur differente** selon le type de bonus

Important :

- le **serveur est deja code**
- dans ce cours, tu ne touches> **pas** a `server.py`
- tu codes **seulement Unity**

A la fin du cours, ton jeu devra :

- recevoir la liste des orbes depuis le serveur
- creer les objets orbes dans la scene
- supprimer les anciennes orbes si elles n'existent plus
- colorer les orbes selon leur bonus
- comprendre qu'un bonus vitesse peut accelerer le vaisseau

## Objectifs

Tu vas comprendre et coder :

- comment lire une nouvelle donnee reseau dans un message `world`
- comment stocker une liste d'objets recus du serveur
- comment creer des `GameObject` automatiquement
- comment afficher une couleur differente selon un type
- comment separer le code en petites fonctions simples

## Ce qui change depuis le cours 3

Avant, le serveur envoyait surtout :

- la liste des joueurs
- la station d'energie
- les tirs

Maintenant, le serveur envoie aussi :

- une liste `orbs`
- un `speedMultiplier`
- un `shotDamage`

Dans ce cours, on va surtout utiliser :

- `orbs`
- `speedMultiplier`

`shotDamage` est present dans le message, mais ce n'est pas l'exercice principal aujourd'hui.

## Le nouveau message world

Le serveur continue d'envoyer un message `world`, mais il est plus complet.

Exemple :

```json
{
  "type": "world",
  "players": [
    {
      "id": "player_1234",
      "name": "Alice",
      "shipId": "spaceship",
      "x": 0,
      "y": 5,
      "z": 0,
      "yaw": 0,
      "pitch": 0,
      "roll": 0,
      "health": 100,
      "energy": 80,
      "score": 3,
      "isAlive": true,
      "respawnSeconds": 0,
      "speedMultiplier": 1.15,
      "shotDamage": 25
    }
  ],
  "station": {
    "x": 20,
    "y": 3,
    "z": 20,
    "size": 6
  },
  "orbs": [
    {
      "id": "orb_1",
      "bonusType": "speed",
      "x": 12,
      "y": 6,
      "z": -8
    },
    {
      "id": "orb_2",
      "bonusType": "health",
      "x": -15,
      "y": 4,
      "z": 18
    }
  ]
}
```

## Les couleurs des orbes

Chaque orbe a un `bonusType`.

Dans le jeu :

- vert = vie
- bleu = energie
- jaune = vitesse
- rouge = degats

Le but est que le joueur comprenne le bonus juste en regardant la couleur.

## Les fichiers a modifier

Aujourd'hui, tu vas surtout travailler dans ces fichiers :

```text
Assets/Scripts/NetworkClient.cs
Assets/Scripts/OrbVisualManager.cs
Assets/Scripts/OrbVisual.cs
```

Tu vas voir dans le projet des commentaires :

```csharp
// TODO Cours 4:
```

Ce sont les morceaux que tu dois coder toi-meme.

## Avant de coder

Checkpoint :

1. Ouvre la scene `SpaceArena`.
2. Verifie que le projet compile.
3. Ouvre les 3 scripts du cours.
4. Repere tous les `TODO Cours 4`.

## Exercice 1 - Preparer le gestionnaire d'orbes

Temps conseille : **10 minutes**

Fichier :

```text
Assets/Scripts/NetworkClient.cs
```

Fonction a completer :

```csharp
private void EnsureOrbVisualManager()
```

### But

Cette fonction doit s'assurer qu'il existe un composant `OrbVisualManager` sur le meme objet que `NetworkClient`.

### Ce que tu dois faire

1. Chercher un `OrbVisualManager` avec `GetComponent`.
2. Si le composant n'existe pas, l'ajouter avec `AddComponent`.
3. Lui donner la reference du `NetworkClient` actuel.

### Indice

Tu as deja presque exactement le meme modele juste au-dessus avec :

```csharp
private void EnsureStationVisualManager()
```

### Pseudo-code

```text
je cherche un OrbVisualManager
si je n'en trouve pas :
    je l'ajoute
je mets sa variable networkClient = this
```

## Exercice 2 - Lire le nouveau message world

Temps conseille : **15 minutes**

Fichier :

```text
Assets/Scripts/NetworkClient.cs
```

Fonction a completer :

```csharp
private void HandleWorldMessage(WorldMessage world)
```

### But

Quand le serveur envoie le message `world`, Unity doit :

- garder la station
- garder les orbes
- prevenir les autres scripts qu'il y a de nouvelles donnees

### Ce que tu dois faire

1. Copier `world.station` dans `CurrentStation`.
2. Copier `world.orbs` dans `CurrentOrbs`.
3. Si `world.orbs` vaut `null`, utiliser `Array.Empty<OrbInfo>()`.
4. Appeler les evenements :
   - `WorldReceived`
   - `StationReceived`
   - `OrbsReceived`

### Indice

Dans le `switch`, le message `world` est deja decode :

```csharp
WorldMessage world = JsonUtility.FromJson<WorldMessage>(json);
```

Tu n'as plus qu'a ranger les donnees et prevenir les autres scripts.

### Pseudo-code

```text
CurrentStation = world.station
CurrentOrbs = world.orbs ou un tableau vide
je previens les scripts qui ecoutent la liste des joueurs
je previens les scripts qui ecoutent la station
je previens les scripts qui ecoutent les orbes
```

## Exercice 3 - Creer ou retrouver une orbe

Temps conseille : **20 minutes**

Fichier :

```text
Assets/Scripts/OrbVisualManager.cs
```

Fonction a completer :

```csharp
private OrbVisual GetOrCreateOrbVisual(string orbId)
```

### But

Cette fonction doit retourner le bon `OrbVisual` :

- soit un ancien deja cree
- soit un nouveau si l'orbe n'existe pas encore

### Ce que tu dois faire

1. Regarder si `orbId` existe deja dans `orbVisuals`.
2. Si oui, retourner l'objet trouve.
3. Sinon, creer un nouveau `GameObject`.
4. Le nommer `"Orb - " + orbId`.
5. Le mettre dans `orbsParent`.
6. Ajouter `OrbVisual`.
7. Le stocker dans `orbVisuals`.
8. Le retourner.

### Indice

Tu peux relire ce dictionnaire :

```csharp
private readonly Dictionary<string, OrbVisual> orbVisuals
```

### Pseudo-code

```text
si le dictionnaire contient deja cet id :
    je retourne le visuel existant

sinon :
    je cree un GameObject
    je l'attache au bon parent
    j'ajoute OrbVisual
    je le range dans le dictionnaire
    je le retourne
```

## Exercice 4 - Mettre a jour toute la liste des orbes

Temps conseille : **25 minutes**

Fichier :

```text
Assets/Scripts/OrbVisualManager.cs
```

Fonction a completer :

```csharp
private void HandleOrbsReceived(OrbInfo[] orbs)
```

### But

Le serveur envoie une **liste complete** d'orbes.

Ton script doit :

- garder les bonnes orbes
- en creer de nouvelles si besoin
- supprimer celles qui ont disparu

### Ce que tu dois faire

1. Vider `orbIdsToRemove`.
2. Ajouter dedans tous les ids deja presents dans `orbVisuals`.
3. Parcourir le tableau `orbs`.
4. Ignorer une orbe si elle est `null` ou si son `id` est vide.
5. Pour chaque orbe valide :
   - recuperer ou creer son visuel
   - appeler `ApplyOrb`
   - retirer son id de `orbIdsToRemove`
6. A la fin, supprimer avec `RemoveOrb` toutes les ids restantes.

### Pourquoi on fait ca ?

Parce que le serveur n'envoie pas seulement "ce qui change".

Il envoie l'etat complet du monde.

Donc :

- si une orbe est encore dans la nouvelle liste, on la garde
- si elle n'est plus dans la liste, on la supprime

### Pseudo-code

```text
je fais la liste des anciennes orbes

pour chaque orbe recue :
    si elle est invalide :
        je passe
    sinon :
        je cree ou recupere son visuel
        je mets a jour son visuel
        j'enleve son id de la liste a supprimer

pour chaque id restant :
    je supprime l'ancienne orbe
```

## Exercice 5 - Appliquer les donnees sur une orbe

Temps conseille : **10 minutes**

Fichier :

```text
Assets/Scripts/OrbVisual.cs
```

Fonction a completer :

```csharp
public void ApplyOrb(OrbInfo orbInfo)
```

### But

Cette fonction prend les donnees reseau d'une orbe et les applique sur l'objet Unity.

### Ce que tu dois faire

1. Sauver `orbInfo.id` dans `orbId`.
2. Sauver `orbInfo.bonusType` dans `bonusType`.
3. Calculer `animationOffset` avec le hash du `orbId`.
4. Placer l'objet dans la scene avec `x`, `y`, `z`.
5. Renommer l'objet avec `"Orb - " + orbId`.
6. Appeler `UpdateOrbColor()`.

### Important

La fonction `EnsureVisual()` est deja codee.

Tu dois penser a l'appeler pour etre sur que la sphere existe avant de changer son apparence.

### Pseudo-code

```text
si orbInfo est null :
    je quitte

je prepare le visuel
je garde l'id
je garde le type de bonus
je calcule un petit decalage d'animation
je place l'objet
je le renomme
je mets a jour sa couleur
```

## Exercice 6 - Choisir la couleur selon le bonus

Temps conseille : **10 minutes**

Fichier :

```text
Assets/Scripts/OrbVisual.cs
```

Fonction a completer :

```csharp
private Color GetColorForBonus(string orbBonusType)
```

### But

Retourner la bonne couleur selon le type de bonus.

### Ce que tu dois faire

1. Faire un `switch`.
2. Retourner une couleur pour :
   - `health`
   - `energy`
   - `speed`
   - `damage`
3. Garder `Color.white` si le type n'est pas connu.

### Exemple de structure

```csharp
switch (orbBonusType)
{
    case "health":
        return ...;

    default:
        return Color.white;
}
```

## Partie observation - Le bonus vitesse

Temps conseille : **10 minutes**

Ici, tu ne codes pas une nouvelle fonction.

Tu observes comment le projet utilise deja la valeur envoyee par le serveur.

Fichier a relire :

```text
Assets/Scripts/SpaceshipController.cs
```

Cherche :

- `currentSpeedMultiplier`
- `playerInfo.speedMultiplier`
- `boostedMoveSpeed`

### Ce qu'il faut comprendre

Le serveur envoie une valeur comme :

```text
speedMultiplier = 1.15
```

Puis Unity fait :

```text
moveSpeed * speedMultiplier
```

Donc :

- si le multiplicateur vaut `1`, la vitesse est normale
- si le multiplicateur vaut `1.2`, le vaisseau est plus rapide

## Checkpoint final

Quand tu as fini, fais ce test :

1. Ouvre `SpaceArena`.
2. Lance Play.
3. Connecte-toi au serveur.
4. Verifie que des orbes apparaissent.
5. Verifie que les couleurs changent selon le bonus.
6. Verifie qu'une orbe disparait si le serveur l'enleve.
7. Tire sur une orbe jaune et observe si le vaisseau devient plus rapide.
