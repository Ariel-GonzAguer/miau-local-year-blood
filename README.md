# miau-local-year-blood

Migración completa de [`miau-local-year`](https://github.com/Ariel-GonzAguer/miau-local-year) a
[Blood](https://blood-lang.org) (v0.0.28), creado por [Gato Rojo Lab](https://gatorojolab.com).
Reproduce la misma interfaz del CLI original en TypeScript: mismos flags, mismo JSON (contrato
`snake_case` estable), mismo HTML autocontenido con gato interactivo, mismo servidor local en
`127.0.0.1` y la suite de tests portada a `test "..."`.

## Instalación rápida

1. Instalá Blood una vez por máquina. La librería estándar viene dentro del toolchain, así que
   no hay paso de instalación de dependencias:

   ```sh
   curl -fsSL https://blood-lang.org/install.sh | sh
   export PATH="$HOME/.blood/bin:$PATH"   # agregalo a ~/.profile o ~/.bashrc
   ```

2. Cloná y compilá:

   ```sh
   git clone https://github.com/Ariel-GonzAguer/miau-local-year-blood
   cd miau-local-year-blood
   blood build . -o miau-local-year
   ```

3. Ejecutá:

   ```sh
   ./miau-local-year ~/repo --year 2026
   ```

El binario resultante es un ejecutable nativo de ~1 MB que solo depende de glibc: no necesita
Node, Blood ni ninguna runtime para correr. Podés copiarlo a cualquier Linux x86-64 (glibc 2.27+)
y usarlo directamente; el toolchain solo hace falta para compilar. En macOS 15+ (Apple Silicon)
compilá en esa máquina con los mismos comandos.

## Uso

```
miau-local-year [paths ...] [--year YEAR] [--json] [--html FILE] [--serve] [--port PORT]
                [--no-color] [--version] [-h]
```

| Ejemplo | Qué hace |
|---|---|
| `miau-local-year ~/repo --year 2026` | Recap del año en la terminal (color automático según TTY) |
| `miau-local-year ~/repo --year 2026 --json` | Informe como JSON |
| `miau-local-year ~/repo --year 2026 --html recap.html` | HTML autocontenido con el gato interactivo |
| `miau-local-year ~/repo --year 2026 --serve` | Sirve el HTML en http://127.0.0.1:8765 |
| `miau-local-year ~/repo --year 2026 --serve --port 9000` | Igual, en el puerto 9000 |
| `miau-local-year ~/repo --year 2025 --no-color` | Otro año, sin colores |

Sin `paths` analiza el directorio actual; con un directorio padre escanea sus hijos y detecta
los repos git que contenga. También acepta `~` y rutas relativas.

### Comando global

El equivalente de `pnpm link --global` de la versión TypeScript: copiá el binario a tu PATH y
usalo desde cualquier directorio.

```sh
cp miau-local-year ~/.local/bin/
miau-local-year ~/repo --year 2026
```

### Informe web con --serve

`--serve` levanta un servidor solo en `127.0.0.1` (sin red saliente). Abrí
http://127.0.0.1:8765 en el navegador, clickeá al gato para que diga miau y detené el proceso
con Ctrl+C. Solo acepta métodos `GET`/`HEAD` y verifica que el header `Host` sea loopback.

## Desarrollo

| Objetivo | Comando |
|---|---|
| Typecheck | `blood check .` |
| Compilar binario | `blood build . -o miau-local-year` |
| Recompilar tras cambiar código | `blood build . -o ~/.local/bin/miau-local-year` |
| Compilar y ejecutar en un paso | `blood run . -- ~/repo --year 2026` |
| Tests | `blood build . -o miau-local-year && MIAU_LOCAL_YEAR_BIN=./miau-local-year blood test .` |
| Lint | `blood lint .` |

El test `CLI exporta JSON, HTML y valida año` lanza el binario construido, como el test
original lanza `dist/cli.js`: construí el binario primero y exportá `MIAU_LOCAL_YEAR_BIN` con
su ruta.

## Requisitos

- Blood 0.0.28 (`blood` en `PATH` o `$HOME/.blood/bin/blood`), solo para compilar y testear.
- Linux x86-64: glibc 2.27+, Clang 16+ y `lld`, CPU Intel Haswell / AMD Zen o más nueva.
  macOS 15+ (Apple Silicon): Xcode Command Line Tools. El binario compilado corre en la
  plataforma donde se compiló.
- `git` del sistema (igual que el original).

## Comparación con la versión TypeScript

| | TypeScript (original) | Blood (este repo) |
|---|---|---|
| Instalar dependencias | `pnpm install` | no existe: la std viene en el toolchain |
| Compilar | `pnpm build` | `blood build . -o miau-local-year` |
| Ejecutar | `node dist/cli.js` (requiere Node) | binario nativo (no requiere nada) |
| Comando global | `pnpm link --global` | copiar el binario al PATH |
| Tests | `pnpm test` | `blood test .` |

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
- La barra de lenguajes de GitHub muestra solo Python porque Linguist (el detector de GitHub)
  aún no conoce Blood: los archivos `.blood` no cuentan para las estadísticas y el único archivo
  clasificable es `gen_assets.py`. El proyecto real está escrito 100% en Blood; `.gitattributes`
  ya declara `*.blood linguist-language=Blood`, así que la barra se corrige sola cuando Linguist
  agregue el lenguaje (hay un PR abierto en github-linguist).

## Créditos y licencia

- Proyecto original en TypeScript: [miau-local-year](https://github.com/Ariel-GonzAguer/miau-local-year),
  creado por [Gato Rojo Lab](https://gatorojolab.com).
- Gato ASCII: Hayley Jane Wakenshaw (Flump), vía
  [asciiart.eu](https://www.asciiart.eu/art/8c5113000921d06a).
- Maullido: [Meow.ogg](https://commons.wikimedia.org/wiki/File:Meow.ogg) de Dan Crosby
  (Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)).
- Licencia: [MIT](LICENSE), Copyright (c) 2026 Gato Rojo Lab.
