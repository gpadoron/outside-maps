# outside-maps

Map tiles and forecast cells for the spoken forecast in the app *Outside: Live Weather*. For the whole world: zoom 5 and 6 everywhere, zoom 7 and 8 in Europe, Turkey, Israel, the United States, Canada, Brazil, Australia and New Zealand. Where a finer tile is missing, the app takes the coarser one.

| Folder | What | Changes |
|---|---|---|
| `m1/z/x_y.webp` | relief map, 1024 x 1024 web-mercator tiles | never; a new edition gets a new folder |
| `e1/z/x_y.webp` | height of the ground, 512 x 512, one grey step = 25 m, 0 = -400 m | never |
| `b/he.tsv.gz`, `b/he/*.ogg` | the sentences of the spoken forecast in Hebrew, recorded in a computer-generated voice: text, start of each word, length, name of the sound. On a rainy day also one line `#rain`: the rain that the stations of the Israel Meteorological Service measured in Israel since midnight, in whole millimetres, with sentences that tell it | after each forecast; kept on the branch `voice` |
| `f/lat_lon.bin` | rain, cloud, snow line and wind for the next days, one 5 x 5 degree cell | after each of the 4 model runs a day, only on the site, not kept in this repository |

The workflow *Forecast* makes `f/` and publishes the site at https://gpadoron.github.io/outside-maps/. It needs no key. It is asked for twice an hour, because GitHub starts scheduled workflows late or drops them, and stops in seconds when there is no newer model run. `tools/tiles.json` says how many tiles each folder has.

## Sources and licences

- **Map colours and water:** © ESA WorldCover project 2021 / contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: combined to tiles, toned and shaded. https://esa-worldcover.org
- **Relief, heights and sea depth:** Terrain Tiles by Mapzen on AWS, made from SRTM, GMTED2010, ETOPO1 and other sources: [full list and credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Changed: shaded, small faults repaired, heights rounded to 25 m.
- **Forecast cells:** based on ECMWF open data, © European Centre for Medium-Range Weather Forecasts, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: cut, averaged in time, rounded, snow line calculated. ECMWF accepts no liability for errors or for how the data are used. https://www.ecmwf.int/en/forecasts/datasets/open-data
- **Measured rain (the line `#rain`):** source: Israel Meteorological Service, https://ims.gov.il. Changed: 10-minute records added up from midnight, rounded to whole millimetres, spread on a grid of quarter degrees, told in sentences. The Israel Meteorological Service is not responsible for this information and is not a party to its publication. The original data are given under the Service's own terms, not under CC BY 4.0. מקור נתוני הגשם שנמדד: השירות המטאורולוגי הישראלי. הנתונים סוכמו ועוגלו. השירות אינו אחראי למידע שמוצג כאן, ואינו צד לפרסומו.
- **Recorded sentences:** computer-generated voice, not a person speaking. [BlueV3](https://huggingface.co/notmax123/BlueV3-onnx) (MIT). Voice from [LibriTTS-R](https://www.openslr.org/141/) by Y. Koizumi et al. (Google), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed. Don't use them to pass for a person or to mislead.

The tiles and cells are given under CC BY 4.0, with the credits above.
