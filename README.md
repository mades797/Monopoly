# Explications

## Mise en contexte

Sachant que l'épreuve était le développement d'une application avec React Typescript comme frontend et Python FastAPI comme backend, j'ai préparé un
"hello world" avec ce setup. 

## Frontend

Je n'ai pas du tout touché au frontend pendant l'épreuve. Ce qu'il y a dans le repo est seulement le "hello world".

## Backend

### Utilisation

#### Installation

Sur Ubuntu:

```shell
sudo apt install sqlite3
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Lancer le serveur

La BD est formatté au lancement du serveur:

```shell
uvicorn app.main:app --reload --port 8000
```

Il y a un script pour populer quelques utilisateurs. Il faut rouler dans
un autre shell:

```shell
sqlite3 monopoly.db < tools/seed_users.sql
```

#### Appels API

La collection Postman `starter-backend.postman_collection.json` contient les appels pour:
- Lister les utilisateurs
- Lister les parties existantes
- Creéer une partie
- Initilialzer une partie (plus ou moins fonctionnel)

### Base de données

__Utilisateurs:__

Il y a une distinction entre `User` et `Player`. Le `User` est l'humain. Le `Player` est l'humain dans le contexte d'une partie. L'humain peut donc faire partie de plusieurs parties en parallèles.

```mermaid
erDiagram
  u[User] {
    string username
    string email
    string password
    bool is_active
    datetime created_at
  }
  p[Player] {
    string name
    int turn_order
  }
  g[Game] {
    string join_code
    string status
    datetime created_at
    Player created_by
  }
  u ||--o{ p : is
  g ||--o{ p : "is playing"
```

__Parties:__

Le court d'une partie est représenté par une série de `GameState`. Les `GameState` sont séparés par des `DiceRoll`. La situation des joueurs à une étape quelconque de la partie, ou d'un `GameState` est représenté par un `PlayerGameState`. Ceci permet de reconstruire toute l'historique d'une partie et de facilement la mettre de côté et de la reprendre plus tard.

```mermaid
erDiagram
g[Game] {
  string join_code
  string status
  datetime created_at
  Player created_by
}
gs[GameState] {
  datetime created_at
  Player current_turn_player_id
}
ps[PlayerGameState] {
  int balance
  int position
  bool in_jail
  bool is_bankrupt
}
dr[DiceRoll] {
  datetime created_at
  Player player_id
  int result
}
g ||--o{ gs : has
gs ||--|{ ps : contains
gs ||--|| dr : has
```

### Ce qu'il manque

- Couleurs (object) des joueurs (soulier, voiture, dée de couture, etc.)
- Les propriétés des joueurs
- Les appels API pour fair avancer la partie (un appel `dice-roll` qui fait avancer les joueurs et gère les détails: Mise en prison, détermine les loyers, distribue le revenue en passant GO, etc.)
- Lien entre `GameState` et le `DiceRoll` qui fait passer au prochain `GameState`
- Tout le frontend
- Tests
- Les transactions: J'aurais sûrement créer une table `Transaction` pour représenter les échanges d'argent et l'achat de propriétés
