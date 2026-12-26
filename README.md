# Typesetter – downloads

Typesetter houdt je zelf geïnstalleerde fonts gelijk op al je Macs, via iCloud Drive, en deelt fonts met je team.

**Nieuwste versie downloaden:**
https://github.com/kinsmencollective/typesetter-releases/raw/main/Typesetter.zip

## Installeren

1. Download en open het zip-bestand. Sleep **Typesetter** naar de map **Apps** (Programma's).
2. Open Typesetter de eerste keer met **rechtsklik → Open**. De app is niet door Apple ondertekend; macOS vraagt
   daarom één keer of je hem wilt openen.
3. Typesetter staat daarna in de menubalk (het pictogram **Aa**).

## Bijwerken

Typesetter zoekt zelf naar nieuwe versies (Instellingen → Updates). Is er een nieuwe versie, dan zie je bovenin
**Installeer en herstart**.

## Wat staat hier

- `Typesetter.zip`: de nieuwste versie van de app.
- `latest.json`: versienummer en download-adres, waar de app naar kijkt.

De broncode staat niet in deze repository.

## Google Fonts-lijst

`google-fonts.json` is de lijst van alle Google Fonts voor de Google Fonts-pagina in Typesetter. GitHub maakt hem
elke maandag opnieuw (`.github/workflows/google-fonts.yml`, `scripts/google-fonts.py`) uit de officiële Google
Fonts-API. Daarvoor staat een sleutel als geheim `GOOGLE_FONTS_API_KEY` in deze repository.
