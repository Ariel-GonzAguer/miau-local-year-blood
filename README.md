# miau-local-year-blood

Migración completa de [`miau-local-year`](https://github.com/Ariel-GonzAguer/miau-local-year) a
[Blood](https://blood.land) (v0.0.28), creado por [Gato Rojo Lab](https://gatorojolab.com).
Reproduce la misma interfaz del CLI original en TypeScript: mismos flags, mismo JSON (contrato
`snake_case` estable), mismo HTML autocontenido con gato interactivo, mismo servidor local en
`127.0.0.1` y la suite de tests portada a `test "..."`.

```
./miau-local-year [paths ...] [--year YEAR] [--json] [--html FILE] [--serve] [--port PORT]
                  [--no-color] [--version] [-h]
```

## Requisitos

- Blood 0.0.28 (`blood` en `PATH` o `$HOME/.blood/bin/blood`).
- Clang 16+ y `lld` para compilar y correr los tests nativos.
- `git` del sistema (igual que el original).

## Comandos

| Objetivo | Comando |
|---|---|
| Typecheck | `blood check .` |
| Compilar binario | `blood build . -o miau-local-year` |
| Tests | `blood build . -o miau-local-year && MIAU_LOCAL_YEAR_BIN=./miau-local-year blood test .` |
| Lint | `blood lint .` |

El test `CLI exporta JSON, HTML y valida año` lanza el binario construido, como el test original
lanza `dist/cli.js`: construí el binario primero y exportá `MIAU_LOCAL_YEAR_BIN` con su ruta.

## Comportamiento

- Recap tipo Spotify Wrapped del trabajo Git del año: terminal con ANSI (condicionado por
  TTY/`NO_COLOR`), HTML autocontenido (sin CDN, con CSP estricta), JSON y servidor HTTP local.
- Filtro de año doble: `--since/--until` en Git y verificación de año en hora local.
- `--serve` usa `std.sys.Net` + `std.sys.Poll` + `std.sys.Signals`, solo acepta loopback
  (`Host` verificado), métodos `GET`/`HEAD`, rutas `/` y `/index.html`; SIGINT/SIGTERM detienen
  con código 0. Canalear la salida (`| head`) termina en 0 por EPIPE, igual que el original.
- Mismos códigos de salida (0/2) y mensajes en español que el CLI original.

## Mapa de módulos

| Archivo | Responsabilidad (equivalente en `src/` del original) |
|---|---|
| `package.blood` | Caps: Fs, Net, Process, Env, Stdio, Clock |
| `types.blood` | Contratos `CommitRecord`, `WrappedReport`, rankings (`types.ts`) |
| `git.blood` | `discover_repos`, `run_git`, `parse_log`, `collect_commits` (`git.ts`) |
| `util.blood` | `fmt`, escapado HTML, tiempo local/UTC (`wrapped.ts` + `html.ts`) |
| `wrapped.blood` | `summarize`, `longest_streak`, premios, `build_wrapped` (`wrapped.ts`) |
| `text.blood` | `render_text` con ANSI (`text.ts`) |
| `assets_cat_art.blood` | CAT_ART (Hayley Jane Wakenshaw, Flump) |
| `assets_html.blood` | CSP y hoja de estilos del informe (`html.ts`) |
| `assets_cat_front.blood` | SVG frontal y script del gato (`cat-front.ts`) |
| `assets_cat_sound.blood` | Maullido como data URI (`cat-sound.ts`) |
| `assets_cat_sprite.blood` | Sprite WebP como data URI (`cat-sprite.ts`) |
| `html.blood` | `render_html`, accesibilidad, gato interactivo (`html.ts`) |
| `server.blood` | `serve_html` en `127.0.0.1` (`server.ts`) |
| `cli.blood` | `parse_args`, validaciones, escritura atómica (`cli.ts`) |
| `main.blood` | Entry `miau_local_year.main`, manejo de EPIPE (`cli.ts` entrypoint) |
| `test.blood` | Suite portada de `test/miau-local-year.test.ts` |
| `gen_assets.py` | Regenera los assets byte-exactos desde los `src/cat-*.ts` originales |

## Notas del puerto

- El tiempo local usa `std.sys.Clock.Live` (`std.time.local`), con el mismo filtro doble
  `--since/--until` + verificación de año local del original.
- Los assets se generan con escapado byte-exacto para que el HTML sirva idéntico; si cambian los
  `src/cat-*.ts` del repo original, regenerá con `python3 gen_assets.py`.
- Las respuestas 405/403/404 envían `Content-Length` en vez del `Transfer-Encoding: chunked` que
  agrega Node; las cabeceras de seguridad y los cuerpos son idénticos.

## Créditos y licencia

- Proyecto original en TypeScript: [miau-local-year](https://github.com/Ariel-GonzAguer/miau-local-year),
  creado por [Gato Rojo Lab](https://gatorojolab.com).
- Gato ASCII: Hayley Jane Wakenshaw (Flump), vía
  [asciiart.eu](https://www.asciiart.eu/art/8c5113000921d06a).
- Maullido: [Meow.ogg](https://commons.wikimedia.org/wiki/File:Meow.ogg) de Dan Crosby
  (Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)).
- Licencia: [MIT](LICENSE), Copyright (c) 2026 Gato Rojo Lab.
