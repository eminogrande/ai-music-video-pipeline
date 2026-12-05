# FIFTY WAYS — Musikvideo mit Emin als Sänger

Song: Paul Simon, *50 Ways to Leave Your Lover* (1975), 3:37 (217.35 s).

## Material im Projektordner

| Datei | Inhalt |
|---|---|
| `audio/50-ways-archive-album.mp3` | der Song, 217.35 s, 322 kbps, Tags: Paul Simon / Still Crazy After All These Years |
| `lyrics.txt` | Liedtext, Vers/Chorus-Struktur |
| `words.json` | Wort-Zeitstempel (faster-whisper small.en, 351 Wörter) |
| `segments.txt` | Zeilen-Zeiten, daraus die Schnittpunkte |
| `fetch_audio.py` | Download-Versuche (YouTube von dieser IP geblockt) |
| `transcribe.py` | Transkription mit Wort-Zeitstempeln |
| `shots.json`, `SHOTLIST.md` | Shot-Liste (vom DeepSeek-Worker) |

YouTube (`ABXtWqmArUU`) ist von dieser IP aus nicht ladbar: Bot-Wall bei yt-dlp, im echten Chromium und bei allen öffentlichen Spiegeln (Cobalt, Piped, Invidious). Das Audio kam deshalb von archive.org (`paul-simon-04-50-ways-to-leave-your-lover`) und ist per Transkript verifiziert.

## Konzept

Ein Gesicht, fünf Ausgänge. Emin ist das einzige Gesicht im Film.

- **Verse:** Emin ist der Erzähler. Er spricht mit "ihr" — und sie ist nie zu sehen. Sie ist die Stimme am Telefon, die Gegensprechanlage, der Drive-thru-Lautsprecher, ein Zettel, ein Lippenstift-Abdruck auf dem Glas, oder einfach die Kamera.
- **Chorus:** Emin spielt die fünf Männer, die der Song beim Namen nennt. Jeder hat seine eigene Welt und sein eigenes Kostüm, sein Kopf bleibt derselbe.
  - Jack — schlüpft zur Hintertür hinaus
  - Stan — macht einen neuen Plan
  - Roy — muss nicht schüchtern sein
  - Gus — springt auf den Bus
  - Lee — legt den Schlüssel ab
- **Outro:** Er ist frei, der Schlüssel liegt da, ein letzter Blick in die Linse.

Die Regeln kommen aus dem Claudia-Kanon (claudia.gallery): Identitätstext in jeden Prompt, Gesichtsbogen als Referenzbild in jede Einstellung, Kostüm wechselt mit der Welt, Typografie wird im Code gezeichnet und nie generiert, Aktionen statt Stimmungsadjektive.

## Pipeline

```mermaid
flowchart TD
  A[Emin: Fotos] --> B[Gesichtsbogen + Referenzbogen<br/>lokal gebaut]
  B --> C[MiniMax H3 Take<br/>reference_image + reference_audio]
  D[Song-Audio] --> E[Vocal-Ausschnitt 2-15 s<br/>pro Take]
  E --> C
  C --> F[ffmpeg: Takes auf Song-Zeiten schneiden]
  F --> G[Typografie im Code<br/>Liedtext, Namen]
  G --> H[Finales MP4 16:9]
```

## Modell-Lage (ehrlich)

- Der Router führt **kein** Video-Modell. `minimax-m4` ist ein Textmodell (Text, Bild und Video als **Eingabe**, Text als Ausgabe). Es kann keine Videos erzeugen.
- MiniMax' Video-Modelle sind die **H3-Familie** (`/v2/video_generation`): `MiniMax-H3`, `MiniMax-H3-Highspeed`, `MiniMax-H3-Lite`.
- Am billigsten und schnellsten: **H3-Lite 480P, $0.025 pro Sekunde**.
- H3 nimmt im Referenzmodus bis zu 9 Referenzbilder und bis zu 3 Audio-Clips (je 2–15 s) entgegen. Damit lässt sich der Gesang als Referenz-Audio an die Lippenbewegung hängen. Ob das Lip-Sync trägt, zeigt der erste Testtake.
- Der Router-Key (`sk-cp-`, M Plan) deckt nur Text ab. Video braucht einen **Pay-as-you-go-Key** von platform.minimax.io.

| Modell | Auflösung | Preis/s | 217 s einmal | mit 3 Versuchen |
|---|---|---|---|---|
| H3-Lite | 480P | $0.025 | $5.43 | $16 |
| H3-Highspeed | 480P | $0.040 | $8.68 | $26 |
| H3-Highspeed | 768P | $0.060 | $13.02 | $39 |
| H3 | 768P | $0.080 | $17.36 | $52 |

## Was ich von Emin brauche

1. **Fotos** (das Modell-Material), ungefiltert, ohne Sonnenbrille, bei gleichmäßigem Licht, möglichst hochauflösend:
   - frontal, neutraler Gesichtsausdruck, 2–3 Varianten
   - Dreiviertel links, Dreiviertel rechts, Profil
   - Ganzkörper frontal und seitlich, schlichte Kleidung, neutraler Hintergrund
   - ein paar Alltagsfotos, damit ich deinen echten Look sehe
2. **Entscheidung zur Stimme:** Lip-Sync auf Paul Simons Stimme (Standard) oder du nimmst dich selbst singend auf.
3. **MiniMax Pay-as-you-go API-Key** für H3 (oder dein OK, dass ich einen Account anlege — dann brauche ich eine Zahlungsmethode von dir).
4. **Format:** 16:9 (Standard) oder 9:16.
5. **Kostümwünsche und No-Gos** (Marken, Logos, Farben, die nie vorkommen sollen).

## Nie

- ein zweites Gesicht, eine zweite Person im Bild
- Logos oder Text auf der Kleidung
- Influencer-Lächeln in die Kamera
- das Wort "young" in einem Prompt, immer ein Alter als Zahl
- Designer- oder Prominentennamen in Prompts (das Kleidungsstück beschreiben)
- generierte Schrift oder UI in den Bildern (Typografie kommt aus dem Code)
