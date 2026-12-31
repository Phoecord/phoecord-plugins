# AI Translate for PhoeCord

> **Community plugin**, not made by the PhoeCord team. By Luner-0, MIT licence, from <https://github.com/Luner-0/phoecord-ai-translate> (commit `0cb4c8d`). Install it from the PhoeCord window; the install steps below are the original ones.

Translates Discord messages with Google Gemini, right inside Discord. It is a plugin for [PhoeCord](https://github.com/Nanda070/phoecord), a mod for Discord's Phoenix client.

- **Click to translate:** choose **AI Translate / Undo** in a message's menu. The translation appears under the original, and only you see it. Choose it again to undo.
- **Auto-translate (off by default):** translates new messages in the channel you are reading and skips the languages you list.

## You need a free Google API key

The plugin does not come with a key. You need your own, and the free one is enough:

1. Open [Google AI Studio](https://aistudio.google.com/apikey) and sign in with a Google account.
2. Create an API key and copy it.
3. Paste it into the plugin's settings (see below).

You do not need to turn on billing. The free key has a limit on requests per minute and per day. **Keep your key private:** never post it or commit it.

## Install

You need PhoeCord (built for and tested with 1.5.11).

1. Download this repository (**Code > Download ZIP**) and unzip it.
2. Open PowerShell in the unzipped folder and run:

   ```powershell
   & "$env:LOCALAPPDATA\PhoeCord\phoecord.exe" install package\ai_translate
   ```

   PhoeCord lists what the plugin can do and asks before it installs. It also warns that the plugin is not from its catalog, which is expected.
3. In Discord, open PhoeCord's plugin settings, choose **AI Translate (Gemini)** and paste your key.

## Settings

| Setting | Default | |
|---|---|---|
| Gemini API key | empty | Your own key from Google AI Studio |
| Translate to | `English` | The language you want to read |
| Gemini model | `gemini-3.5-flash-lite` | If it is busy or at its limit, `gemini-3.1-flash-lite` is tried once |
| Auto-translate | off | Translates the channel you are reading, at most one request every 10 seconds |
| Languages not to translate | `English` | One per line |

## Privacy

Messages you translate are sent to Google. With auto-translate on, that includes other people's messages in the channels you read. On the free tier, Google may use what is sent to improve its products, so leave auto-translate off for private conversations. Your key is stored in PhoeCord's `config.toml` on your PC and is only sent to Google.

Discord does not allow modified clients. Use this at your own risk. This project is not affiliated with Discord, Google or PhoeCord.

## Build it yourself

You need [Rust](https://rustup.rs) 1.88 or newer.

```powershell
rustup target add wasm32-wasip2
cargo build --release --target wasm32-wasip2
Copy-Item target\wasm32-wasip2\release\ai_translate.wasm package\ai_translate\plugin.wasm
```

## License

[MIT](LICENSE)
