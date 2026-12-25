# AdoBot

Telegram bot that fetches Ado art from booru-style sources (Yande.re,
Danbooru, Safebooru, Zerochan, Nekosia, E-shuushuu), deduplicates it
perceptually (phash, SQLite), sends it to the group as albums, and deletes
the local copies. It also posts one random art every 4 hours to every
group it knows and greets new members with one.

The bot only works in group/supergroup chats.

## Run

```sh
pip install -r requirements.txt
BOT_TOKEN=<token from @BotFather> python bot.py
```

Or with Docker:

```sh
docker build -t adobot .
docker run -e BOT_TOKEN=<token> -v adobot-data:/data adobot
```

`bot.py --token <token>` writes the token to `/etc/adobot.env`
(mode 0600; override the path with `ADOBOT_ENV`) for the systemd unit in
`aur/adobot.service`.

## Configuration (environment)

| Variable | Default | Meaning |
|---|---|---|
| `BOT_TOKEN` | — (required) | Telegram bot token |
| `PORT` | `8080` | Health-check HTTP port |
| `DATA_DIR` | repo dir (`/data` in Docker) | Where `bot_users.json`, `known_chats.json`, downloads and the dedup DB live |
| `ALLOWED_CHAT_IDS` | empty = any group | Comma-separated chat ids the bot responds in |
| `MAX_FETCH_COUNT` | `20` | Max images per fetch request |
| `MAX_DOWNLOAD_BYTES` | `52428800` (50 MB) | Per-file download cap; larger files are skipped |
| `VERIFY_TLS` | `true` | Set to `false` only behind an intercepting proxy that breaks certificate verification |
| `https_proxy` / `http_proxy` | unset | Proxy for Telegram and source requests |

## Commands

- `/menu` — pick source → tag → count
- `/fetch <member> <source> [count] [tag] [photo|doc]` — one-shot fetch
- `/tags <member>`, `/sources` — list what's available
- `/mode doc|photo` — send as files (full res) or inline photos
- `/random` — one random art

## Tests

```sh
pip install pytest
pytest
```
