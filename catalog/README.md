# Fields of the World Benchmark Data

Training and evaluation data for models that delineate agricultural field
boundaries. Each chip is a fixed 2 km cell of a shared, MGRS-derived grid,
carrying label masks rasterized from official field boundary declarations, the
field outlines they were cut from, and the four quarterly Sentinel-2 mosaics of
the collection's year. One collection per country or region and year. The
benchmark's train / validation / test splits for every chip are in one table,
[`chips.parquet`](https://data.source.coop/ftw/benchmark-data/chips/chips.parquet), in the
[all-chips collection](https://source.coop/ftw/benchmark-data/chips).

This is version 2 of the benchmark introduced in [Fields of The World
(AAAI 2025)](https://doi.org/10.1609/aaai.v39i27.35034). The boundaries come
from the [harmonized field boundary
catalog](https://source.coop/ftw/harmonized-field-data), which republishes each
country's own parcel declarations in one schema; the chips, masks and imagery
here are cut from it with
[ftw-dataset-tools](https://github.com/fieldsoftheworld/ftw-dataset-tools)
(`ftwd`) from a recipe committed in the [source
repository](https://github.com/fieldsoftheworld/benchmark-data-catalog/tree/main/datasets),
so any collection can be rebuilt from the harmonized edition it names.

[Browse the whole catalog](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/catalog.json)
· [map of every chip](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/chips/collection.json)
· [agent guide](https://source.coop/ftw/benchmark-data/AGENTS.md)
· [the paper](https://arxiv.org/abs/2409.16252)
· [version 1.0](https://source.coop/kerner-lab/fields-of-the-world)

## Collections

<!-- collections:start -->
**180 collections · 3,232,321 chips · 296,238,357 field polygons**

| Thumbnail | Collection | Chips | Imagery | Field polygon license | Source | Browse |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="https://data.source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021/thumbnail.webp" alt="Cambodia/Vietnam (AI4SF) — 2021" width="120"> | [Cambodia/Vietnam (AI4SF) — 2021](https://source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021) | 797 | 797 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ai4sf_ml](https://source.coop/ftw/harmonized-field-data/ai4sf_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2018/thumbnail.webp" alt="Austria — 2018" width="120"> | [Austria — 2018](https://source.coop/ftw/benchmark-data/at/at_2018) | 15,483 | 15,483 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2019/thumbnail.webp" alt="Austria — 2019" width="120"> | [Austria — 2019](https://source.coop/ftw/benchmark-data/at/at_2019) | 15,481 | 15,481 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2020/thumbnail.webp" alt="Austria — 2020" width="120"> | [Austria — 2020](https://source.coop/ftw/benchmark-data/at/at_2020) | 15,483 | 15,483 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2021/thumbnail.webp" alt="Austria — 2021" width="120"> | [Austria — 2021](https://source.coop/ftw/benchmark-data/at/at_2021) | 15,490 | 15,490 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2022/thumbnail.webp" alt="Austria — 2022" width="120"> | [Austria — 2022](https://source.coop/ftw/benchmark-data/at/at_2022) | 15,474 | 15,474 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2023/thumbnail.webp" alt="Austria — 2023" width="120"> | [Austria — 2023](https://source.coop/ftw/benchmark-data/at/at_2023) | 15,478 | 15,478 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2024/thumbnail.webp" alt="Austria — 2024" width="120"> | [Austria — 2024](https://source.coop/ftw/benchmark-data/at/at_2024) | 15,496 | 15,496 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2025/thumbnail.webp" alt="Austria — 2025" width="120"> | [Austria — 2025](https://source.coop/ftw/benchmark-data/at/at_2025) | 15,498 | 15,498 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018/thumbnail.webp" alt="Belgium, Flanders — 2018" width="120"> | [Belgium, Flanders — 2018](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018) | 3,209 | 3,209 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019/thumbnail.webp" alt="Belgium, Flanders — 2019" width="120"> | [Belgium, Flanders — 2019](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019) | 3,215 | 3,215 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020/thumbnail.webp" alt="Belgium, Flanders — 2020" width="120"> | [Belgium, Flanders — 2020](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020) | 3,211 | 3,211 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021/thumbnail.webp" alt="Belgium, Flanders — 2021" width="120"> | [Belgium, Flanders — 2021](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021) | 3,213 | 3,213 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022/thumbnail.webp" alt="Belgium, Flanders — 2022" width="120"> | [Belgium, Flanders — 2022](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022) | 3,216 | 3,216 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023/thumbnail.webp" alt="Belgium, Flanders — 2023" width="120"> | [Belgium, Flanders — 2023](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023) | 3,218 | 3,218 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024/thumbnail.webp" alt="Belgium, Flanders — 2024" width="120"> | [Belgium, Flanders — 2024](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024) | 3,219 | 3,219 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025/thumbnail.webp" alt="Belgium, Flanders — 2025" width="120"> | [Belgium, Flanders — 2025](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025) | 3,215 | 3,215 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_wal/be_wal_2022/thumbnail.webp" alt="Belgium, Wallonia — 2022" width="120"> | [Belgium, Wallonia — 2022](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) | 3,881 | 3,881 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/be_wal](https://source.coop/ftw/harmonized-field-data/be_wal) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_wal/be_wal_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2021/thumbnail.webp" alt="Bulgaria — 2021" width="120"> | [Bulgaria — 2021](https://source.coop/ftw/benchmark-data/bg/bg_2021) | 19,488 | 19,488 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2022/thumbnail.webp" alt="Bulgaria — 2022" width="120"> | [Bulgaria — 2022](https://source.coop/ftw/benchmark-data/bg/bg_2022) | 19,531 | 19,531 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2023/thumbnail.webp" alt="Bulgaria — 2023" width="120"> | [Bulgaria — 2023](https://source.coop/ftw/benchmark-data/bg/bg_2023) | 19,304 | 19,304 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2024/thumbnail.webp" alt="Bulgaria — 2024" width="120"> | [Bulgaria — 2024](https://source.coop/ftw/benchmark-data/bg/bg_2024) | 19,666 | 19,666 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2025/thumbnail.webp" alt="Bulgaria — 2025" width="120"> | [Bulgaria — 2025](https://source.coop/ftw/benchmark-data/bg/bg_2025) | 19,734 | 19,734 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/thumbnail.webp" alt="West Bahia, Brazil — 2020" width="120"> | [West Bahia, Brazil — 2020](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020) | 1,171 | 1,171 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/br_ba_lem](https://source.coop/ftw/harmonized-field-data/br_ba_lem) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ag_2025/thumbnail.webp" alt="Switzerland, Aargau — 2025" width="120"> | [Switzerland, Aargau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ag_2025) | 421 | 421 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ag_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ai_2025/thumbnail.webp" alt="Switzerland, Appenzell Innerrhoden — 2025" width="120"> | [Switzerland, Appenzell Innerrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ai_2025) | 37 | 37 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ai_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ar_2025/thumbnail.webp" alt="Switzerland, Appenzell Ausserrhoden — 2025" width="120"> | [Switzerland, Appenzell Ausserrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ar_2025) | 68 | 68 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ar_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_be_2025/thumbnail.webp" alt="Switzerland, Bern — 2025" width="120"> | [Switzerland, Bern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_be_2025) | 1,227 | 1,227 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_be_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_bl_2025/thumbnail.webp" alt="Switzerland, Basel-Landschaft — 2025" width="120"> | [Switzerland, Basel-Landschaft — 2025](https://source.coop/ftw/benchmark-data/ch/ch_bl_2025) | 186 | 186 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_bl_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_fr_2025/thumbnail.webp" alt="Switzerland, Fribourg — 2025" width="120"> | [Switzerland, Fribourg — 2025](https://source.coop/ftw/benchmark-data/ch/ch_fr_2025) | 435 | 435 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_fr_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ge_2025/thumbnail.webp" alt="Switzerland, Geneva — 2025" width="120"> | [Switzerland, Geneva — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ge_2025) | 68 | 68 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ge_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ju_2025/thumbnail.webp" alt="Switzerland, Jura — 2025" width="120"> | [Switzerland, Jura — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ju_2025) | 252 | 252 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ju_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_lu_2025/thumbnail.webp" alt="Switzerland, Luzern — 2025" width="120"> | [Switzerland, Luzern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_lu_2025) | 437 | 437 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_lu_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sg_2025/thumbnail.webp" alt="Switzerland, St. Gallen — 2025" width="120"> | [Switzerland, St. Gallen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sg_2025) | 437 | 437 stored | [Restricted use (Nutzungsbedingungen für Geodaten des Kantons St.Gallen)](https://www.sg.ch/bauen/geoinformation/datenbezug/agb.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sh_2025/thumbnail.webp" alt="Switzerland, Schaffhausen — 2025" width="120"> | [Switzerland, Schaffhausen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sh_2025) | 73 | 73 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_so_2025/thumbnail.webp" alt="Switzerland, Solothurn — 2025" width="120"> | [Switzerland, Solothurn — 2025](https://source.coop/ftw/benchmark-data/ch/ch_so_2025) | 285 | 285 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_so_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sz_2025/thumbnail.webp" alt="Switzerland, Schwyz — 2025" width="120"> | [Switzerland, Schwyz — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sz_2025) | 183 | 183 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sz_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_tg_2025/thumbnail.webp" alt="Switzerland, Thurgau — 2025" width="120"> | [Switzerland, Thurgau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_tg_2025) | 249 | 249 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_tg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ur_2025/thumbnail.webp" alt="Switzerland, Uri — 2025" width="120"> | [Switzerland, Uri — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ur_2025) | 52 | 52 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ur_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_vs_2025/thumbnail.webp" alt="Switzerland, Valais — 2025" width="120"> | [Switzerland, Valais — 2025](https://source.coop/ftw/benchmark-data/ch/ch_vs_2025) | 346 | 346 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_vs_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_zg_2025/thumbnail.webp" alt="Switzerland, Zug — 2025" width="120"> | [Switzerland, Zug — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zg_2025) | 58 | 58 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_zg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_zh_2025/thumbnail.webp" alt="Switzerland, Zürich — 2025" width="120"> | [Switzerland, Zürich — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zh_2025) | 508 | 508 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_zh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2019/thumbnail.webp" alt="Czechia — 2019" width="120"> | [Czechia — 2019](https://source.coop/ftw/benchmark-data/cz/cz_2019) | 15,122 | 15,122 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2020/thumbnail.webp" alt="Czechia — 2020" width="120"> | [Czechia — 2020](https://source.coop/ftw/benchmark-data/cz/cz_2020) | 15,237 | 15,237 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2021/thumbnail.webp" alt="Czechia — 2021" width="120"> | [Czechia — 2021](https://source.coop/ftw/benchmark-data/cz/cz_2021) | 15,211 | 15,211 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2022/thumbnail.webp" alt="Czechia — 2022" width="120"> | [Czechia — 2022](https://source.coop/ftw/benchmark-data/cz/cz_2022) | 15,229 | 15,229 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2023/thumbnail.webp" alt="Czechia — 2023" width="120"> | [Czechia — 2023](https://source.coop/ftw/benchmark-data/cz/cz_2023) | 15,692 | 15,692 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2024/thumbnail.webp" alt="Czechia — 2024" width="120"> | [Czechia — 2024](https://source.coop/ftw/benchmark-data/cz/cz_2024) | 15,680 | 15,680 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2025/thumbnail.webp" alt="Czechia — 2025" width="120"> | [Czechia — 2025](https://source.coop/ftw/benchmark-data/cz/cz_2025) | 15,478 | 15,478 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_nds/de_nds_2025/thumbnail.webp" alt="Germany, Lower Saxony/Bremen/Hamburg — 2025" width="120"> | [Germany, Lower Saxony/Bremen/Hamburg — 2025](https://source.coop/ftw/benchmark-data/de_nds/de_nds_2025) | 11,401 | 11,401 stored | [DL-DE-BY-2.0](https://spdx.org/licenses/DL-DE-BY-2.0.html) | [harmonized/de_nds](https://source.coop/ftw/harmonized-field-data/de_nds) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_nds/de_nds_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2023/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2023" width="120"> | [Germany, Schleswig-Holstein — 2023](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2023) | 3,709 | 3,709 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2024/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2024" width="120"> | [Germany, Schleswig-Holstein — 2024](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2024) | 3,708 | 3,708 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2025/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2025" width="120"> | [Germany, Schleswig-Holstein — 2025](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2025) | 3,708 | 3,708 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2017/thumbnail.webp" alt="Denmark — 2017" width="120"> | [Denmark — 2017](https://source.coop/ftw/benchmark-data/dk/dk_2017) | 10,498 | 10,498 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2018/thumbnail.webp" alt="Denmark — 2018" width="120"> | [Denmark — 2018](https://source.coop/ftw/benchmark-data/dk/dk_2018) | 10,480 | 10,480 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2019/thumbnail.webp" alt="Denmark — 2019" width="120"> | [Denmark — 2019](https://source.coop/ftw/benchmark-data/dk/dk_2019) | 10,475 | 10,475 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2020/thumbnail.webp" alt="Denmark — 2020" width="120"> | [Denmark — 2020](https://source.coop/ftw/benchmark-data/dk/dk_2020) | 10,457 | 10,457 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2021/thumbnail.webp" alt="Denmark — 2021" width="120"> | [Denmark — 2021](https://source.coop/ftw/benchmark-data/dk/dk_2021) | 10,445 | 10,445 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2022/thumbnail.webp" alt="Denmark — 2022" width="120"> | [Denmark — 2022](https://source.coop/ftw/benchmark-data/dk/dk_2022) | 10,429 | 10,429 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2023/thumbnail.webp" alt="Denmark — 2023" width="120"> | [Denmark — 2023](https://source.coop/ftw/benchmark-data/dk/dk_2023) | 10,434 | 10,434 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2024/thumbnail.webp" alt="Denmark — 2024" width="120"> | [Denmark — 2024](https://source.coop/ftw/benchmark-data/dk/dk_2024) | 10,450 | 10,450 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2025/thumbnail.webp" alt="Denmark — 2025" width="120"> | [Denmark — 2025](https://source.coop/ftw/benchmark-data/dk/dk_2025) | 10,455 | 10,455 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021/thumbnail.webp" alt="Lithuania (EuroCrops) — 2021" width="120"> | [Lithuania (EuroCrops) — 2021](https://source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021) | 14,091 | 14,091 stored | [CC-BY-SA-4.0](https://spdx.org/licenses/CC-BY-SA-4.0.html) | [harmonized/ec_lt](https://source.coop/ftw/harmonized-field-data/ec_lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2017/thumbnail.webp" alt="Estonia — 2017" width="120"> | [Estonia — 2017](https://source.coop/ftw/benchmark-data/ee/ee_2017) | 8,308 | 8,308 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2018/thumbnail.webp" alt="Estonia — 2018" width="120"> | [Estonia — 2018](https://source.coop/ftw/benchmark-data/ee/ee_2018) | 8,324 | 8,324 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2019/thumbnail.webp" alt="Estonia — 2019" width="120"> | [Estonia — 2019](https://source.coop/ftw/benchmark-data/ee/ee_2019) | 8,448 | 8,448 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2020/thumbnail.webp" alt="Estonia — 2020" width="120"> | [Estonia — 2020](https://source.coop/ftw/benchmark-data/ee/ee_2020) | 8,474 | 8,474 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2021/thumbnail.webp" alt="Estonia — 2021" width="120"> | [Estonia — 2021](https://source.coop/ftw/benchmark-data/ee/ee_2021) | 8,500 | 8,500 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2022/thumbnail.webp" alt="Estonia — 2022" width="120"> | [Estonia — 2022](https://source.coop/ftw/benchmark-data/ee/ee_2022) | 8,517 | 8,517 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2023/thumbnail.webp" alt="Estonia — 2023" width="120"> | [Estonia — 2023](https://source.coop/ftw/benchmark-data/ee/ee_2023) | 8,173 | 8,173 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2024/thumbnail.webp" alt="Estonia — 2024" width="120"> | [Estonia — 2024](https://source.coop/ftw/benchmark-data/ee/ee_2024) | 8,128 | 8,128 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es/es_2025/thumbnail.webp" alt="Spain, wall to wall — 2025" width="120"> | [Spain, wall to wall — 2025](https://source.coop/ftw/benchmark-data/es/es_2025) | 55,270 | 55,270 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es](https://source.coop/ftw/harmonized-field-data/es) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es/es_po_2025/thumbnail.webp" alt="Spain, presence only — 2025" width="120"> | [Spain, presence only — 2025](https://source.coop/ftw/benchmark-data/es/es_po_2025) | 31,393 | 31,393 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es](https://source.coop/ftw/harmonized-field-data/es) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_po_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/thumbnail.webp" alt="Spain, Catalonia — 2024" width="120"> | [Spain, Catalonia — 2024](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024) | 6,136 | 6,136 stored | [Llicència oberta d'ús d'informació - Catalunya](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/) | [harmonized/es_cat](https://source.coop/ftw/harmonized-field-data/es_cat) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_cm/es_cm_2024/thumbnail.webp" alt="Spain, Castilla-La Mancha — 2024" width="120"> | [Spain, Castilla-La Mancha — 2024](https://source.coop/ftw/benchmark-data/es_cm/es_cm_2024) | 18,429 | 18,429 stored | [CC-BY-SA-4.0](https://spdx.org/licenses/CC-BY-SA-4.0.html) | [harmonized/es_cm](https://source.coop/ftw/harmonized-field-data/es_cm) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_cm/es_cm_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_ib/es_ib_2024/thumbnail.webp" alt="Spain, Balearic Islands — 2024" width="120"> | [Spain, Balearic Islands — 2024](https://source.coop/ftw/benchmark-data/es_ib/es_ib_2024) | 972 | 972 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es_ib](https://source.coop/ftw/harmonized-field-data/es_ib) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_ib/es_ib_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_vc/es_vc_2024/thumbnail.webp" alt="Spain, Valencian Community — 2024" width="120"> | [Spain, Valencian Community — 2024](https://source.coop/ftw/benchmark-data/es_vc/es_vc_2024) | 5,229 | 5,229 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es_vc](https://source.coop/ftw/harmonized-field-data/es_vc) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_vc/es_vc_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2020/thumbnail.webp" alt="Finland — 2020" width="120"> | [Finland — 2020](https://source.coop/ftw/benchmark-data/fi/fi_2020) | 39,718 | 39,718 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2021/thumbnail.webp" alt="Finland — 2021" width="120"> | [Finland — 2021](https://source.coop/ftw/benchmark-data/fi/fi_2021) | 39,693 | 39,693 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2022/thumbnail.webp" alt="Finland — 2022" width="120"> | [Finland — 2022](https://source.coop/ftw/benchmark-data/fi/fi_2022) | 39,434 | 39,434 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2023/thumbnail.webp" alt="Finland — 2023" width="120"> | [Finland — 2023](https://source.coop/ftw/benchmark-data/fi/fi_2023) | 39,028 | 39,028 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2024/thumbnail.webp" alt="Finland — 2024" width="120"> | [Finland — 2024](https://source.coop/ftw/benchmark-data/fi/fi_2024) | 38,760 | 38,760 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2025/thumbnail.webp" alt="Finland — 2025" width="120"> | [Finland — 2025](https://source.coop/ftw/benchmark-data/fi/fi_2025) | 38,460 | 38,460 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2017/thumbnail.webp" alt="France — 2017" width="120"> | [France — 2017](https://source.coop/ftw/benchmark-data/fr/fr_2017) | 124,695 | 124,695 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2018/thumbnail.webp" alt="France — 2018" width="120"> | [France — 2018](https://source.coop/ftw/benchmark-data/fr/fr_2018) | 124,637 | 124,637 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2019/thumbnail.webp" alt="France — 2019" width="120"> | [France — 2019](https://source.coop/ftw/benchmark-data/fr/fr_2019) | 124,715 | 124,715 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2020/thumbnail.webp" alt="France — 2020" width="120"> | [France — 2020](https://source.coop/ftw/benchmark-data/fr/fr_2020) | 124,753 | 124,753 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2021/thumbnail.webp" alt="France — 2021" width="120"> | [France — 2021](https://source.coop/ftw/benchmark-data/fr/fr_2021) | 124,771 | 124,771 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2022/thumbnail.webp" alt="France — 2022" width="120"> | [France — 2022](https://source.coop/ftw/benchmark-data/fr/fr_2022) | 124,806 | 124,806 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2023/thumbnail.webp" alt="France — 2023" width="120"> | [France — 2023](https://source.coop/ftw/benchmark-data/fr/fr_2023) | 124,726 | 124,726 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2024/thumbnail.webp" alt="France — 2024" width="120"> | [France — 2024](https://source.coop/ftw/benchmark-data/fr/fr_2024) | 124,727 | 124,727 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2017/thumbnail.webp" alt="GloCAB — 2017" width="120"> | [GloCAB — 2017](https://source.coop/ftw/benchmark-data/glocab/glocab_2017) | 6,067 | 6,067 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2018/thumbnail.webp" alt="GloCAB — 2018" width="120"> | [GloCAB — 2018](https://source.coop/ftw/benchmark-data/glocab/glocab_2018) | 598 | 598 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2019/thumbnail.webp" alt="GloCAB — 2019" width="120"> | [GloCAB — 2019](https://source.coop/ftw/benchmark-data/glocab/glocab_2019) | 5,010 | 5,010 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2020/thumbnail.webp" alt="GloCAB — 2020" width="120"> | [GloCAB — 2020](https://source.coop/ftw/benchmark-data/glocab/glocab_2020) | 12,559 | 12,559 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2017/thumbnail.webp" alt="Croatia — 2017" width="120"> | [Croatia — 2017](https://source.coop/ftw/benchmark-data/hr/hr_2017) | 10,791 | 10,791 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2018/thumbnail.webp" alt="Croatia — 2018" width="120"> | [Croatia — 2018](https://source.coop/ftw/benchmark-data/hr/hr_2018) | 10,819 | 10,819 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2019/thumbnail.webp" alt="Croatia — 2019" width="120"> | [Croatia — 2019](https://source.coop/ftw/benchmark-data/hr/hr_2019) | 10,816 | 10,816 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2020/thumbnail.webp" alt="Croatia — 2020" width="120"> | [Croatia — 2020](https://source.coop/ftw/benchmark-data/hr/hr_2020) | 10,837 | 10,837 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2021/thumbnail.webp" alt="Croatia — 2021" width="120"> | [Croatia — 2021](https://source.coop/ftw/benchmark-data/hr/hr_2021) | 10,851 | 10,851 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2022/thumbnail.webp" alt="Croatia — 2022" width="120"> | [Croatia — 2022](https://source.coop/ftw/benchmark-data/hr/hr_2022) | 10,811 | 10,811 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2023/thumbnail.webp" alt="Croatia — 2023" width="120"> | [Croatia — 2023](https://source.coop/ftw/benchmark-data/hr/hr_2023) | 10,771 | 10,771 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2024/thumbnail.webp" alt="Croatia — 2024" width="120"> | [Croatia — 2024](https://source.coop/ftw/benchmark-data/hr/hr_2024) | 10,729 | 10,729 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2022/thumbnail.webp" alt="Ireland — 2022" width="120"> | [Ireland — 2022](https://source.coop/ftw/benchmark-data/ie/ie_2022) | 17,423 | 17,423 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2023/thumbnail.webp" alt="Ireland — 2023" width="120"> | [Ireland — 2023](https://source.coop/ftw/benchmark-data/ie/ie_2023) | 17,434 | 17,434 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2024/thumbnail.webp" alt="Ireland — 2024" width="120"> | [Ireland — 2024](https://source.coop/ftw/benchmark-data/ie/ie_2024) | 17,434 | 17,434 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020/thumbnail.webp" alt="India 10k — 2020" width="120"> | [India 10k — 2020](https://source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020) | 2,411 | 2,411 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/in_10k_ml](https://source.coop/ftw/harmonized-field-data/in_10k_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2018/thumbnail.webp" alt="Italy, Tuscany — 2018" width="120"> | [Italy, Tuscany — 2018](https://source.coop/ftw/benchmark-data/it_1/it_1_2018) | 4,788 | 4,788 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2019/thumbnail.webp" alt="Italy, Tuscany — 2019" width="120"> | [Italy, Tuscany — 2019](https://source.coop/ftw/benchmark-data/it_1/it_1_2019) | 5,003 | 5,003 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2020/thumbnail.webp" alt="Italy, Tuscany — 2020" width="120"> | [Italy, Tuscany — 2020](https://source.coop/ftw/benchmark-data/it_1/it_1_2020) | 4,963 | 4,963 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2022/thumbnail.webp" alt="Italy, Tuscany — 2022" width="120"> | [Italy, Tuscany — 2022](https://source.coop/ftw/benchmark-data/it_1/it_1_2022) | 4,966 | 4,966 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2021/thumbnail.webp" alt="Japan — 2021" width="120"> | [Japan — 2021](https://source.coop/ftw/benchmark-data/jp/jp_2021) | 63,769 | 63,769 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2022/thumbnail.webp" alt="Japan — 2022" width="120"> | [Japan — 2022](https://source.coop/ftw/benchmark-data/jp/jp_2022) | 63,707 | 63,707 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2023/thumbnail.webp" alt="Japan — 2023" width="120"> | [Japan — 2023](https://source.coop/ftw/benchmark-data/jp/jp_2023) | 63,705 | 63,705 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2024/thumbnail.webp" alt="Japan — 2024" width="120"> | [Japan — 2024](https://source.coop/ftw/benchmark-data/jp/jp_2024) | 63,690 | 63,690 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2017/thumbnail.webp" alt="Mapping Africa — 2017" width="120"> | [Mapping Africa — 2017](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2017) | 6,977 | 6,977 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2018/thumbnail.webp" alt="Mapping Africa — 2018" width="120"> | [Mapping Africa — 2018](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2018) | 7,224 | 7,224 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2019/thumbnail.webp" alt="Mapping Africa — 2019" width="120"> | [Mapping Africa — 2019](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2019) | 7,361 | 7,361 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2020/thumbnail.webp" alt="Mapping Africa — 2020" width="120"> | [Mapping Africa — 2020](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2020) | 7,768 | 7,768 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2021/thumbnail.webp" alt="Mapping Africa — 2021" width="120"> | [Mapping Africa — 2021](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2021) | 7,152 | 7,152 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2022/thumbnail.webp" alt="Mapping Africa — 2022" width="120"> | [Mapping Africa — 2022](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2022) | 7,272 | 7,272 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2023/thumbnail.webp" alt="Mapping Africa — 2023" width="120"> | [Mapping Africa — 2023](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2023) | 6,971 | 6,971 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lt/lt_2024/thumbnail.webp" alt="Lithuania — 2024" width="120"> | [Lithuania — 2024](https://source.coop/ftw/benchmark-data/lt/lt_2024) | 14,740 | 14,740 stored | [Non-commercial use only (National Paying Agency, Lithuania)](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B7AF3F5B2-DC58-4EC5-916C-813E994B2DCF%7D) | [harmonized/lt](https://source.coop/ftw/harmonized-field-data/lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lt/lt_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lt/lt_2025/thumbnail.webp" alt="Lithuania — 2025" width="120"> | [Lithuania — 2025](https://source.coop/ftw/benchmark-data/lt/lt_2025) | 14,755 | 14,755 stored | [Non-commercial use only (National Paying Agency, Lithuania)](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B7AF3F5B2-DC58-4EC5-916C-813E994B2DCF%7D) | [harmonized/lt](https://source.coop/ftw/harmonized-field-data/lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lt/lt_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2017/thumbnail.webp" alt="Latvia — 2017" width="120"> | [Latvia — 2017](https://source.coop/ftw/benchmark-data/lv/lv_2017) | 13,623 | 13,623 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2018/thumbnail.webp" alt="Latvia — 2018" width="120"> | [Latvia — 2018](https://source.coop/ftw/benchmark-data/lv/lv_2018) | 13,645 | 13,645 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2019/thumbnail.webp" alt="Latvia — 2019" width="120"> | [Latvia — 2019](https://source.coop/ftw/benchmark-data/lv/lv_2019) | 13,672 | 13,672 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2020/thumbnail.webp" alt="Latvia — 2020" width="120"> | [Latvia — 2020](https://source.coop/ftw/benchmark-data/lv/lv_2020) | 13,687 | 13,687 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2021/thumbnail.webp" alt="Latvia — 2021" width="120"> | [Latvia — 2021](https://source.coop/ftw/benchmark-data/lv/lv_2021) | 13,680 | 13,680 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2022/thumbnail.webp" alt="Latvia — 2022" width="120"> | [Latvia — 2022](https://source.coop/ftw/benchmark-data/lv/lv_2022) | 13,664 | 13,664 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2023/thumbnail.webp" alt="Latvia — 2023" width="120"> | [Latvia — 2023](https://source.coop/ftw/benchmark-data/lv/lv_2023) | 13,625 | 13,625 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2024/thumbnail.webp" alt="Latvia — 2024" width="120"> | [Latvia — 2024](https://source.coop/ftw/benchmark-data/lv/lv_2024) | 13,656 | 13,656 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2025/thumbnail.webp" alt="Latvia — 2025" width="120"> | [Latvia — 2025](https://source.coop/ftw/benchmark-data/lv/lv_2025) | 13,657 | 13,657 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2017/thumbnail.webp" alt="Netherlands (Crops) — 2017" width="120"> | [Netherlands (Crops) — 2017](https://source.coop/ftw/benchmark-data/nl/nl_2017) | 8,043 | 8,043 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2018/thumbnail.webp" alt="Netherlands (Crops) — 2018" width="120"> | [Netherlands (Crops) — 2018](https://source.coop/ftw/benchmark-data/nl/nl_2018) | 8,043 | 8,043 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2019/thumbnail.webp" alt="Netherlands (Crops) — 2019" width="120"> | [Netherlands (Crops) — 2019](https://source.coop/ftw/benchmark-data/nl/nl_2019) | 8,025 | 8,025 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2020/thumbnail.webp" alt="Netherlands (Crops) — 2020" width="120"> | [Netherlands (Crops) — 2020](https://source.coop/ftw/benchmark-data/nl/nl_2020) | 8,036 | 8,036 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2021/thumbnail.webp" alt="Netherlands (Crops) — 2021" width="120"> | [Netherlands (Crops) — 2021](https://source.coop/ftw/benchmark-data/nl/nl_2021) | 8,038 | 8,038 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2022/thumbnail.webp" alt="Netherlands (Crops) — 2022" width="120"> | [Netherlands (Crops) — 2022](https://source.coop/ftw/benchmark-data/nl/nl_2022) | 8,038 | 8,038 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2023/thumbnail.webp" alt="Netherlands (Crops) — 2023" width="120"> | [Netherlands (Crops) — 2023](https://source.coop/ftw/benchmark-data/nl/nl_2023) | 8,055 | 8,055 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2024/thumbnail.webp" alt="Netherlands (Crops) — 2024" width="120"> | [Netherlands (Crops) — 2024](https://source.coop/ftw/benchmark-data/nl/nl_2024) | 8,034 | 8,034 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2025/thumbnail.webp" alt="Netherlands (Crops) — 2025" width="120"> | [Netherlands (Crops) — 2025](https://source.coop/ftw/benchmark-data/nl/nl_2025) | 8,021 | 8,021 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2017/thumbnail.webp" alt="Portugal — 2017" width="120"> | [Portugal — 2017](https://source.coop/ftw/benchmark-data/pt/pt_2017) | 20,563 | 20,563 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2018/thumbnail.webp" alt="Portugal — 2018" width="120"> | [Portugal — 2018](https://source.coop/ftw/benchmark-data/pt/pt_2018) | 20,642 | 20,642 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2019/thumbnail.webp" alt="Portugal — 2019" width="120"> | [Portugal — 2019](https://source.coop/ftw/benchmark-data/pt/pt_2019) | 21,035 | 21,035 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2020/thumbnail.webp" alt="Portugal — 2020" width="120"> | [Portugal — 2020](https://source.coop/ftw/benchmark-data/pt/pt_2020) | 20,563 | 20,563 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2021/thumbnail.webp" alt="Portugal — 2021" width="120"> | [Portugal — 2021](https://source.coop/ftw/benchmark-data/pt/pt_2021) | 21,022 | 21,022 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2022/thumbnail.webp" alt="Portugal — 2022" width="120"> | [Portugal — 2022](https://source.coop/ftw/benchmark-data/pt/pt_2022) | 21,054 | 21,054 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2023/thumbnail.webp" alt="Portugal — 2023" width="120"> | [Portugal — 2023](https://source.coop/ftw/benchmark-data/pt/pt_2023) | 20,516 | 20,516 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2025/thumbnail.webp" alt="Portugal — 2025" width="120"> | [Portugal — 2025](https://source.coop/ftw/benchmark-data/pt/pt_2025) | 20,983 | 20,983 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021/thumbnail.webp" alt="Rwanda — 2021" width="120"> | [Rwanda — 2021](https://source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021) | 72 | 72 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/rw_rwanda_ml](https://source.coop/ftw/harmonized-field-data/rw_rwanda_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2017/thumbnail.webp" alt="Sweden — 2017" width="120"> | [Sweden — 2017](https://source.coop/ftw/benchmark-data/se/se_2017) | 35,502 | 35,502 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2018/thumbnail.webp" alt="Sweden — 2018" width="120"> | [Sweden — 2018](https://source.coop/ftw/benchmark-data/se/se_2018) | 35,341 | 35,341 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2019/thumbnail.webp" alt="Sweden — 2019" width="120"> | [Sweden — 2019](https://source.coop/ftw/benchmark-data/se/se_2019) | 35,427 | 35,427 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2020/thumbnail.webp" alt="Sweden — 2020" width="120"> | [Sweden — 2020](https://source.coop/ftw/benchmark-data/se/se_2020) | 35,418 | 35,418 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2021/thumbnail.webp" alt="Sweden — 2021" width="120"> | [Sweden — 2021](https://source.coop/ftw/benchmark-data/se/se_2021) | 35,362 | 35,362 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2022/thumbnail.webp" alt="Sweden — 2022" width="120"> | [Sweden — 2022](https://source.coop/ftw/benchmark-data/se/se_2022) | 35,267 | 35,267 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2023/thumbnail.webp" alt="Sweden — 2023" width="120"> | [Sweden — 2023](https://source.coop/ftw/benchmark-data/se/se_2023) | 35,278 | 35,278 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2024/thumbnail.webp" alt="Sweden — 2024" width="120"> | [Sweden — 2024](https://source.coop/ftw/benchmark-data/se/se_2024) | 35,237 | 35,237 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2025/thumbnail.webp" alt="Sweden — 2025" width="120"> | [Sweden — 2025](https://source.coop/ftw/benchmark-data/se/se_2025) | 35,481 | 35,481 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2019/thumbnail.webp" alt="Slovenia — 2019" width="120"> | [Slovenia — 2019](https://source.coop/ftw/benchmark-data/si/si_2019) | 4,635 | 4,635 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2020/thumbnail.webp" alt="Slovenia — 2020" width="120"> | [Slovenia — 2020](https://source.coop/ftw/benchmark-data/si/si_2020) | 4,618 | 4,618 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2021/thumbnail.webp" alt="Slovenia — 2021" width="120"> | [Slovenia — 2021](https://source.coop/ftw/benchmark-data/si/si_2021) | 4,622 | 4,622 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2022/thumbnail.webp" alt="Slovenia — 2022" width="120"> | [Slovenia — 2022](https://source.coop/ftw/benchmark-data/si/si_2022) | 4,625 | 4,625 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2023/thumbnail.webp" alt="Slovenia — 2023" width="120"> | [Slovenia — 2023](https://source.coop/ftw/benchmark-data/si/si_2023) | 4,621 | 4,621 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2024/thumbnail.webp" alt="Slovenia — 2024" width="120"> | [Slovenia — 2024](https://source.coop/ftw/benchmark-data/si/si_2024) | 4,624 | 4,624 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2018/thumbnail.webp" alt="Slovakia — 2018" width="120"> | [Slovakia — 2018](https://source.coop/ftw/benchmark-data/sk/sk_2018) | 10,388 | 10,388 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2019/thumbnail.webp" alt="Slovakia — 2019" width="120"> | [Slovakia — 2019](https://source.coop/ftw/benchmark-data/sk/sk_2019) | 10,414 | 10,414 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2020/thumbnail.webp" alt="Slovakia — 2020" width="120"> | [Slovakia — 2020](https://source.coop/ftw/benchmark-data/sk/sk_2020) | 10,443 | 10,443 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2021/thumbnail.webp" alt="Slovakia — 2021" width="120"> | [Slovakia — 2021](https://source.coop/ftw/benchmark-data/sk/sk_2021) | 10,431 | 10,431 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2022/thumbnail.webp" alt="Slovakia — 2022" width="120"> | [Slovakia — 2022](https://source.coop/ftw/benchmark-data/sk/sk_2022) | 10,421 | 10,421 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2023/thumbnail.webp" alt="Slovakia — 2023" width="120"> | [Slovakia — 2023](https://source.coop/ftw/benchmark-data/sk/sk_2023) | 10,125 | 10,125 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2024/thumbnail.webp" alt="Slovakia — 2024" width="120"> | [Slovakia — 2024](https://source.coop/ftw/benchmark-data/sk/sk_2024) | 10,562 | 10,562 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2025/thumbnail.webp" alt="Slovakia — 2025" width="120"> | [Slovakia — 2025](https://source.coop/ftw/benchmark-data/sk/sk_2025) | 10,557 | 10,557 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020/thumbnail.webp" alt="Trazo with splits — 2020" width="120"> | [Trazo with splits — 2020](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020) | 3,688 | 3,688 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021/thumbnail.webp" alt="Trazo with splits — 2021" width="120"> | [Trazo with splits — 2021](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021) | 498 | 498 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022/thumbnail.webp" alt="Trazo with splits — 2022" width="120"> | [Trazo with splits — 2022](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022) | 590 | 590 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023/thumbnail.webp" alt="Trazo with splits — 2023" width="120"> | [Trazo with splits — 2023](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023) | 499 | 499 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024/thumbnail.webp" alt="Trazo with splits — 2024" width="120"> | [Trazo with splits — 2024](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024) | 1,371 | 1,371 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017/thumbnail.webp" alt="South Africa (Fusion) — 2017" width="120"> | [South Africa (Fusion) — 2017](https://source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017) | 306 | 306 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/za_fusion_ml](https://source.coop/ftw/harmonized-field-data/za_fusion_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017/collection.json) |

### What each collection carries

| Collection | Label masks | Sentinel-2 imagery | HCAT crop labels |
| --- | --- | --- | --- |
| [Cambodia/Vietnam (AI4SF) — 2021](https://source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021) | 797 | 797 stored | none |
| [Austria — 2018](https://source.coop/ftw/benchmark-data/at/at_2018) | 15,483 | 15,483 stored | 15,483 |
| [Austria — 2019](https://source.coop/ftw/benchmark-data/at/at_2019) | 15,481 | 15,481 stored | 15,481 |
| [Austria — 2020](https://source.coop/ftw/benchmark-data/at/at_2020) | 15,483 | 15,483 stored | 15,483 |
| [Austria — 2021](https://source.coop/ftw/benchmark-data/at/at_2021) | 15,490 | 15,490 stored | 15,490 |
| [Austria — 2022](https://source.coop/ftw/benchmark-data/at/at_2022) | 15,474 | 15,474 stored | 15,474 |
| [Austria — 2023](https://source.coop/ftw/benchmark-data/at/at_2023) | 15,478 | 15,478 stored | 15,478 |
| [Austria — 2024](https://source.coop/ftw/benchmark-data/at/at_2024) | 15,496 | 15,496 stored | 15,496 |
| [Austria — 2025](https://source.coop/ftw/benchmark-data/at/at_2025) | 15,498 | 15,498 stored | 15,498 |
| [Belgium, Flanders — 2018](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018) | 3,209 | 3,209 stored | 3,209 |
| [Belgium, Flanders — 2019](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019) | 3,215 | 3,215 stored | 3,215 |
| [Belgium, Flanders — 2020](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020) | 3,211 | 3,211 stored | 3,211 |
| [Belgium, Flanders — 2021](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021) | 3,213 | 3,213 stored | 3,213 |
| [Belgium, Flanders — 2022](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022) | 3,216 | 3,216 stored | 3,216 |
| [Belgium, Flanders — 2023](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023) | 3,218 | 3,218 stored | 3,218 |
| [Belgium, Flanders — 2024](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024) | 3,219 | 3,219 stored | 3,219 |
| [Belgium, Flanders — 2025](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025) | 3,215 | 3,215 stored | 3,215 |
| [Belgium, Wallonia — 2022](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) | 3,881 | 3,881 stored | 3,881 |
| [Bulgaria — 2021](https://source.coop/ftw/benchmark-data/bg/bg_2021) | 19,488 | 19,488 stored | none |
| [Bulgaria — 2022](https://source.coop/ftw/benchmark-data/bg/bg_2022) | 19,531 | 19,531 stored | none |
| [Bulgaria — 2023](https://source.coop/ftw/benchmark-data/bg/bg_2023) | 19,304 | 19,304 stored | none |
| [Bulgaria — 2024](https://source.coop/ftw/benchmark-data/bg/bg_2024) | 19,666 | 19,666 stored | none |
| [Bulgaria — 2025](https://source.coop/ftw/benchmark-data/bg/bg_2025) | 19,734 | 19,734 stored | none |
| [West Bahia, Brazil — 2020](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020) | 1,171 | 1,171 stored | none |
| [Switzerland, Aargau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ag_2025) | 421 | 421 stored | 421 |
| [Switzerland, Appenzell Innerrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ai_2025) | 37 | 37 stored | 37 |
| [Switzerland, Appenzell Ausserrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ar_2025) | 68 | 68 stored | 68 |
| [Switzerland, Bern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_be_2025) | 1,227 | 1,227 stored | 1,227 |
| [Switzerland, Basel-Landschaft — 2025](https://source.coop/ftw/benchmark-data/ch/ch_bl_2025) | 186 | 186 stored | 186 |
| [Switzerland, Fribourg — 2025](https://source.coop/ftw/benchmark-data/ch/ch_fr_2025) | 435 | 435 stored | 435 |
| [Switzerland, Geneva — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ge_2025) | 68 | 68 stored | 68 |
| [Switzerland, Jura — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ju_2025) | 252 | 252 stored | 252 |
| [Switzerland, Luzern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_lu_2025) | 437 | 437 stored | 437 |
| [Switzerland, St. Gallen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sg_2025) | 437 | 437 stored | 437 |
| [Switzerland, Schaffhausen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sh_2025) | 73 | 73 stored | 73 |
| [Switzerland, Solothurn — 2025](https://source.coop/ftw/benchmark-data/ch/ch_so_2025) | 285 | 285 stored | 285 |
| [Switzerland, Schwyz — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sz_2025) | 183 | 183 stored | 183 |
| [Switzerland, Thurgau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_tg_2025) | 249 | 249 stored | 249 |
| [Switzerland, Uri — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ur_2025) | 52 | 52 stored | 52 |
| [Switzerland, Valais — 2025](https://source.coop/ftw/benchmark-data/ch/ch_vs_2025) | 346 | 346 stored | 346 |
| [Switzerland, Zug — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zg_2025) | 58 | 58 stored | 58 |
| [Switzerland, Zürich — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zh_2025) | 508 | 508 stored | 508 |
| [Czechia — 2019](https://source.coop/ftw/benchmark-data/cz/cz_2019) | 15,122 | 15,122 stored | 15,122 |
| [Czechia — 2020](https://source.coop/ftw/benchmark-data/cz/cz_2020) | 15,237 | 15,237 stored | 15,237 |
| [Czechia — 2021](https://source.coop/ftw/benchmark-data/cz/cz_2021) | 15,211 | 15,211 stored | 15,211 |
| [Czechia — 2022](https://source.coop/ftw/benchmark-data/cz/cz_2022) | 15,229 | 15,229 stored | 15,229 |
| [Czechia — 2023](https://source.coop/ftw/benchmark-data/cz/cz_2023) | 15,692 | 15,692 stored | 15,692 |
| [Czechia — 2024](https://source.coop/ftw/benchmark-data/cz/cz_2024) | 15,680 | 15,680 stored | 15,680 |
| [Czechia — 2025](https://source.coop/ftw/benchmark-data/cz/cz_2025) | 15,478 | 15,478 stored | 15,478 |
| [Germany, Lower Saxony/Bremen/Hamburg — 2025](https://source.coop/ftw/benchmark-data/de_nds/de_nds_2025) | 11,401 | 11,401 stored | 11,401 |
| [Germany, Schleswig-Holstein — 2023](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2023) | 3,709 | 3,709 stored | none |
| [Germany, Schleswig-Holstein — 2024](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2024) | 3,708 | 3,708 stored | none |
| [Germany, Schleswig-Holstein — 2025](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2025) | 3,708 | 3,708 stored | none |
| [Denmark — 2017](https://source.coop/ftw/benchmark-data/dk/dk_2017) | 10,498 | 10,498 stored | 10,498 |
| [Denmark — 2018](https://source.coop/ftw/benchmark-data/dk/dk_2018) | 10,480 | 10,480 stored | 10,480 |
| [Denmark — 2019](https://source.coop/ftw/benchmark-data/dk/dk_2019) | 10,475 | 10,475 stored | 10,475 |
| [Denmark — 2020](https://source.coop/ftw/benchmark-data/dk/dk_2020) | 10,457 | 10,457 stored | 10,457 |
| [Denmark — 2021](https://source.coop/ftw/benchmark-data/dk/dk_2021) | 10,445 | 10,445 stored | 10,445 |
| [Denmark — 2022](https://source.coop/ftw/benchmark-data/dk/dk_2022) | 10,429 | 10,429 stored | 10,429 |
| [Denmark — 2023](https://source.coop/ftw/benchmark-data/dk/dk_2023) | 10,434 | 10,434 stored | 10,434 |
| [Denmark — 2024](https://source.coop/ftw/benchmark-data/dk/dk_2024) | 10,450 | 10,450 stored | 10,450 |
| [Denmark — 2025](https://source.coop/ftw/benchmark-data/dk/dk_2025) | 10,455 | 10,455 stored | 10,455 |
| [Lithuania (EuroCrops) — 2021](https://source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021) | 14,091 | 14,091 stored | 14,091 |
| [Estonia — 2017](https://source.coop/ftw/benchmark-data/ee/ee_2017) | 8,308 | 8,308 stored | 8,308 |
| [Estonia — 2018](https://source.coop/ftw/benchmark-data/ee/ee_2018) | 8,324 | 8,324 stored | 8,324 |
| [Estonia — 2019](https://source.coop/ftw/benchmark-data/ee/ee_2019) | 8,448 | 8,448 stored | 8,448 |
| [Estonia — 2020](https://source.coop/ftw/benchmark-data/ee/ee_2020) | 8,474 | 8,474 stored | 8,474 |
| [Estonia — 2021](https://source.coop/ftw/benchmark-data/ee/ee_2021) | 8,500 | 8,500 stored | 8,500 |
| [Estonia — 2022](https://source.coop/ftw/benchmark-data/ee/ee_2022) | 8,517 | 8,517 stored | 8,517 |
| [Estonia — 2023](https://source.coop/ftw/benchmark-data/ee/ee_2023) | 8,173 | 8,173 stored | 8,173 |
| [Estonia — 2024](https://source.coop/ftw/benchmark-data/ee/ee_2024) | 8,128 | 8,128 stored | 8,128 |
| [Spain, wall to wall — 2025](https://source.coop/ftw/benchmark-data/es/es_2025) | 55,270 | 55,270 stored | 55,155 |
| [Spain, presence only — 2025](https://source.coop/ftw/benchmark-data/es/es_po_2025) | 31,393 | 31,393 stored | 31,393 |
| [Spain, Catalonia — 2024](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024) | 6,136 | 6,136 stored | 6,136 |
| [Spain, Castilla-La Mancha — 2024](https://source.coop/ftw/benchmark-data/es_cm/es_cm_2024) | 18,429 | 18,429 stored | 18,429 |
| [Spain, Balearic Islands — 2024](https://source.coop/ftw/benchmark-data/es_ib/es_ib_2024) | 972 | 972 stored | none |
| [Spain, Valencian Community — 2024](https://source.coop/ftw/benchmark-data/es_vc/es_vc_2024) | 5,229 | 5,229 stored | 5,229 |
| [Finland — 2020](https://source.coop/ftw/benchmark-data/fi/fi_2020) | 39,718 | 39,718 stored | 39,718 |
| [Finland — 2021](https://source.coop/ftw/benchmark-data/fi/fi_2021) | 39,693 | 39,693 stored | 39,693 |
| [Finland — 2022](https://source.coop/ftw/benchmark-data/fi/fi_2022) | 39,434 | 39,434 stored | 39,434 |
| [Finland — 2023](https://source.coop/ftw/benchmark-data/fi/fi_2023) | 39,028 | 39,028 stored | 39,028 |
| [Finland — 2024](https://source.coop/ftw/benchmark-data/fi/fi_2024) | 38,760 | 38,760 stored | 38,760 |
| [Finland — 2025](https://source.coop/ftw/benchmark-data/fi/fi_2025) | 38,460 | 38,460 stored | 38,460 |
| [France — 2017](https://source.coop/ftw/benchmark-data/fr/fr_2017) | 124,695 | 124,695 stored | 124,695 |
| [France — 2018](https://source.coop/ftw/benchmark-data/fr/fr_2018) | 124,637 | 124,637 stored | 124,637 |
| [France — 2019](https://source.coop/ftw/benchmark-data/fr/fr_2019) | 124,715 | 124,715 stored | 124,715 |
| [France — 2020](https://source.coop/ftw/benchmark-data/fr/fr_2020) | 124,753 | 124,753 stored | 124,753 |
| [France — 2021](https://source.coop/ftw/benchmark-data/fr/fr_2021) | 124,771 | 124,771 stored | 124,771 |
| [France — 2022](https://source.coop/ftw/benchmark-data/fr/fr_2022) | 124,806 | 124,806 stored | 124,806 |
| [France — 2023](https://source.coop/ftw/benchmark-data/fr/fr_2023) | 124,726 | 124,726 stored | 124,684 |
| [France — 2024](https://source.coop/ftw/benchmark-data/fr/fr_2024) | 124,727 | 124,727 stored | 124,689 |
| [GloCAB — 2017](https://source.coop/ftw/benchmark-data/glocab/glocab_2017) | 6,067 | 6,067 stored | none |
| [GloCAB — 2018](https://source.coop/ftw/benchmark-data/glocab/glocab_2018) | 598 | 598 stored | none |
| [GloCAB — 2019](https://source.coop/ftw/benchmark-data/glocab/glocab_2019) | 5,010 | 5,010 stored | none |
| [GloCAB — 2020](https://source.coop/ftw/benchmark-data/glocab/glocab_2020) | 12,559 | 12,559 stored | none |
| [Croatia — 2017](https://source.coop/ftw/benchmark-data/hr/hr_2017) | 10,791 | 10,791 stored | 10,791 |
| [Croatia — 2018](https://source.coop/ftw/benchmark-data/hr/hr_2018) | 10,819 | 10,819 stored | 10,819 |
| [Croatia — 2019](https://source.coop/ftw/benchmark-data/hr/hr_2019) | 10,816 | 10,816 stored | 10,816 |
| [Croatia — 2020](https://source.coop/ftw/benchmark-data/hr/hr_2020) | 10,837 | 10,837 stored | 10,837 |
| [Croatia — 2021](https://source.coop/ftw/benchmark-data/hr/hr_2021) | 10,851 | 10,851 stored | 10,851 |
| [Croatia — 2022](https://source.coop/ftw/benchmark-data/hr/hr_2022) | 10,811 | 10,811 stored | 10,811 |
| [Croatia — 2023](https://source.coop/ftw/benchmark-data/hr/hr_2023) | 10,771 | 10,771 stored | 10,771 |
| [Croatia — 2024](https://source.coop/ftw/benchmark-data/hr/hr_2024) | 10,729 | 10,729 stored | 10,729 |
| [Ireland — 2022](https://source.coop/ftw/benchmark-data/ie/ie_2022) | 17,423 | 17,423 stored | 17,423 |
| [Ireland — 2023](https://source.coop/ftw/benchmark-data/ie/ie_2023) | 17,434 | 17,434 stored | 17,434 |
| [Ireland — 2024](https://source.coop/ftw/benchmark-data/ie/ie_2024) | 17,434 | 17,434 stored | 17,434 |
| [India 10k — 2020](https://source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020) | 2,411 | 2,411 stored | none |
| [Italy, Tuscany — 2018](https://source.coop/ftw/benchmark-data/it_1/it_1_2018) | 4,788 | 4,788 stored | 4,788 |
| [Italy, Tuscany — 2019](https://source.coop/ftw/benchmark-data/it_1/it_1_2019) | 5,003 | 5,003 stored | 5,003 |
| [Italy, Tuscany — 2020](https://source.coop/ftw/benchmark-data/it_1/it_1_2020) | 4,963 | 4,963 stored | 4,963 |
| [Italy, Tuscany — 2022](https://source.coop/ftw/benchmark-data/it_1/it_1_2022) | 4,966 | 4,966 stored | 4,966 |
| [Japan — 2021](https://source.coop/ftw/benchmark-data/jp/jp_2021) | 63,769 | 63,769 stored | none |
| [Japan — 2022](https://source.coop/ftw/benchmark-data/jp/jp_2022) | 63,707 | 63,707 stored | none |
| [Japan — 2023](https://source.coop/ftw/benchmark-data/jp/jp_2023) | 63,705 | 63,705 stored | none |
| [Japan — 2024](https://source.coop/ftw/benchmark-data/jp/jp_2024) | 63,690 | 63,690 stored | none |
| [Mapping Africa — 2017](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2017) | 6,977 | 6,977 stored | none |
| [Mapping Africa — 2018](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2018) | 7,224 | 7,224 stored | none |
| [Mapping Africa — 2019](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2019) | 7,361 | 7,361 stored | none |
| [Mapping Africa — 2020](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2020) | 7,768 | 7,768 stored | none |
| [Mapping Africa — 2021](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2021) | 7,152 | 7,152 stored | none |
| [Mapping Africa — 2022](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2022) | 7,272 | 7,272 stored | none |
| [Mapping Africa — 2023](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2023) | 6,971 | 6,971 stored | none |
| [Lithuania — 2024](https://source.coop/ftw/benchmark-data/lt/lt_2024) | 14,740 | 14,740 stored | 14,740 |
| [Lithuania — 2025](https://source.coop/ftw/benchmark-data/lt/lt_2025) | 14,755 | 14,755 stored | 14,755 |
| [Latvia — 2017](https://source.coop/ftw/benchmark-data/lv/lv_2017) | 13,623 | 13,623 stored | 13,623 |
| [Latvia — 2018](https://source.coop/ftw/benchmark-data/lv/lv_2018) | 13,645 | 13,645 stored | 13,645 |
| [Latvia — 2019](https://source.coop/ftw/benchmark-data/lv/lv_2019) | 13,672 | 13,672 stored | 13,672 |
| [Latvia — 2020](https://source.coop/ftw/benchmark-data/lv/lv_2020) | 13,687 | 13,687 stored | 13,687 |
| [Latvia — 2021](https://source.coop/ftw/benchmark-data/lv/lv_2021) | 13,680 | 13,680 stored | 13,680 |
| [Latvia — 2022](https://source.coop/ftw/benchmark-data/lv/lv_2022) | 13,664 | 13,664 stored | 13,664 |
| [Latvia — 2023](https://source.coop/ftw/benchmark-data/lv/lv_2023) | 13,625 | 13,625 stored | 13,625 |
| [Latvia — 2024](https://source.coop/ftw/benchmark-data/lv/lv_2024) | 13,656 | 13,656 stored | 13,656 |
| [Latvia — 2025](https://source.coop/ftw/benchmark-data/lv/lv_2025) | 13,657 | 13,657 stored | 13,657 |
| [Netherlands (Crops) — 2017](https://source.coop/ftw/benchmark-data/nl/nl_2017) | 8,043 | 8,043 stored | 8,043 |
| [Netherlands (Crops) — 2018](https://source.coop/ftw/benchmark-data/nl/nl_2018) | 8,043 | 8,043 stored | 8,043 |
| [Netherlands (Crops) — 2019](https://source.coop/ftw/benchmark-data/nl/nl_2019) | 8,025 | 8,025 stored | 8,025 |
| [Netherlands (Crops) — 2020](https://source.coop/ftw/benchmark-data/nl/nl_2020) | 8,036 | 8,036 stored | 8,036 |
| [Netherlands (Crops) — 2021](https://source.coop/ftw/benchmark-data/nl/nl_2021) | 8,038 | 8,038 stored | 8,038 |
| [Netherlands (Crops) — 2022](https://source.coop/ftw/benchmark-data/nl/nl_2022) | 8,038 | 8,038 stored | 8,038 |
| [Netherlands (Crops) — 2023](https://source.coop/ftw/benchmark-data/nl/nl_2023) | 8,055 | 8,055 stored | 8,055 |
| [Netherlands (Crops) — 2024](https://source.coop/ftw/benchmark-data/nl/nl_2024) | 8,034 | 8,034 stored | 8,034 |
| [Netherlands (Crops) — 2025](https://source.coop/ftw/benchmark-data/nl/nl_2025) | 8,021 | 8,021 stored | 8,021 |
| [Portugal — 2017](https://source.coop/ftw/benchmark-data/pt/pt_2017) | 20,563 | 20,563 stored | 20,563 |
| [Portugal — 2018](https://source.coop/ftw/benchmark-data/pt/pt_2018) | 20,642 | 20,642 stored | 20,642 |
| [Portugal — 2019](https://source.coop/ftw/benchmark-data/pt/pt_2019) | 21,035 | 21,035 stored | 21,035 |
| [Portugal — 2020](https://source.coop/ftw/benchmark-data/pt/pt_2020) | 20,563 | 20,563 stored | 20,563 |
| [Portugal — 2021](https://source.coop/ftw/benchmark-data/pt/pt_2021) | 21,022 | 21,022 stored | 21,022 |
| [Portugal — 2022](https://source.coop/ftw/benchmark-data/pt/pt_2022) | 21,054 | 21,054 stored | 21,054 |
| [Portugal — 2023](https://source.coop/ftw/benchmark-data/pt/pt_2023) | 20,516 | 20,516 stored | 20,516 |
| [Portugal — 2025](https://source.coop/ftw/benchmark-data/pt/pt_2025) | 20,983 | 20,983 stored | 20,983 |
| [Rwanda — 2021](https://source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021) | 72 | 72 stored | none |
| [Sweden — 2017](https://source.coop/ftw/benchmark-data/se/se_2017) | 35,502 | 35,502 stored | 35,502 |
| [Sweden — 2018](https://source.coop/ftw/benchmark-data/se/se_2018) | 35,341 | 35,341 stored | 35,341 |
| [Sweden — 2019](https://source.coop/ftw/benchmark-data/se/se_2019) | 35,427 | 35,427 stored | 35,427 |
| [Sweden — 2020](https://source.coop/ftw/benchmark-data/se/se_2020) | 35,418 | 35,418 stored | 35,418 |
| [Sweden — 2021](https://source.coop/ftw/benchmark-data/se/se_2021) | 35,362 | 35,362 stored | 35,362 |
| [Sweden — 2022](https://source.coop/ftw/benchmark-data/se/se_2022) | 35,267 | 35,267 stored | 35,267 |
| [Sweden — 2023](https://source.coop/ftw/benchmark-data/se/se_2023) | 35,278 | 35,278 stored | 35,278 |
| [Sweden — 2024](https://source.coop/ftw/benchmark-data/se/se_2024) | 35,237 | 35,237 stored | 35,237 |
| [Sweden — 2025](https://source.coop/ftw/benchmark-data/se/se_2025) | 35,481 | 35,481 stored | 35,481 |
| [Slovenia — 2019](https://source.coop/ftw/benchmark-data/si/si_2019) | 4,635 | 4,635 stored | 4,635 |
| [Slovenia — 2020](https://source.coop/ftw/benchmark-data/si/si_2020) | 4,618 | 4,618 stored | 4,618 |
| [Slovenia — 2021](https://source.coop/ftw/benchmark-data/si/si_2021) | 4,622 | 4,622 stored | 4,622 |
| [Slovenia — 2022](https://source.coop/ftw/benchmark-data/si/si_2022) | 4,625 | 4,625 stored | 4,625 |
| [Slovenia — 2023](https://source.coop/ftw/benchmark-data/si/si_2023) | 4,621 | 4,621 stored | 4,621 |
| [Slovenia — 2024](https://source.coop/ftw/benchmark-data/si/si_2024) | 4,624 | 4,624 stored | 4,624 |
| [Slovakia — 2018](https://source.coop/ftw/benchmark-data/sk/sk_2018) | 10,388 | 10,388 stored | 10,388 |
| [Slovakia — 2019](https://source.coop/ftw/benchmark-data/sk/sk_2019) | 10,414 | 10,414 stored | 10,414 |
| [Slovakia — 2020](https://source.coop/ftw/benchmark-data/sk/sk_2020) | 10,443 | 10,443 stored | 10,443 |
| [Slovakia — 2021](https://source.coop/ftw/benchmark-data/sk/sk_2021) | 10,431 | 10,431 stored | 10,431 |
| [Slovakia — 2022](https://source.coop/ftw/benchmark-data/sk/sk_2022) | 10,421 | 10,421 stored | 10,421 |
| [Slovakia — 2023](https://source.coop/ftw/benchmark-data/sk/sk_2023) | 10,125 | 10,125 stored | 10,125 |
| [Slovakia — 2024](https://source.coop/ftw/benchmark-data/sk/sk_2024) | 10,562 | 10,562 stored | 10,562 |
| [Slovakia — 2025](https://source.coop/ftw/benchmark-data/sk/sk_2025) | 10,557 | 10,557 stored | 10,557 |
| [Trazo with splits — 2020](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020) | 3,688 | 3,688 stored | none |
| [Trazo with splits — 2021](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021) | 498 | 498 stored | none |
| [Trazo with splits — 2022](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022) | 590 | 590 stored | none |
| [Trazo with splits — 2023](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023) | 499 | 499 stored | none |
| [Trazo with splits — 2024](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024) | 1,371 | 1,371 stored | none |
| [South Africa (Fusion) — 2017](https://source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017) | 306 | 306 stored | 306 |

`stored` means four-band GeoTIFFs (red, green, blue, NIR at 10 m) clipped to the chip's mask footprint and published with it: the Q1-Q4 Sentinel-2 quarterly cloudless mosaics of the collection's year (and planting/harvest scenes, where a collection has them). `linked` means the chip's imagery items point at whole Sentinel-2 scenes on the source STAC API, for a reader to window. A chip with no imagery still carries its masks (and its row in the all-chips table) — pair it with imagery of your own, on the footprint in `items.parquet`.

145 background collections are in the [background group](https://source.coop/ftw/benchmark-data/background) (grid cells without fields, with all-zero masks) and not counted above.
<!-- collections:end -->

## Quick start

Everything here runs against the published files over HTTPS: no download, no
credentials, no catalog walk.

Each collection publishes `items.parquet`, a
[stac-geoparquet](https://github.com/stac-utils/stac-geoparquet) mirror of every
STAC item it has, with a public URL for every asset. Joined with the
all-chips table, which has the splits, one query is enough to build a training
list — chip id, split, and the URLs of the rasters themselves:

```sql
INSTALL httpfs; LOAD httpfs;

SELECT i.id,
       c.split_admin2_v1 AS split,
       i."ftw:field_coverage_pct",
       i.assets.semantic_2class_mask.href AS mask,
       i.assets.q3_image.href             AS q3_image
FROM read_parquet('https://data.source.coop/ftw/benchmark-data/ee/ee_2024/items.parquet') i
JOIN read_parquet('https://data.source.coop/ftw/benchmark-data/chips/chips.parquet') c
  ON c.dataset = 'ee_2024' AND i.id = c.id || '_2024'
WHERE c.split_admin2_v1 = 'train'
LIMIT 5;
```

Swap `ee_2024` (and its year) for any collection id in the table above, and
`split_admin2_v1` for any split column (see "Splits across collections" below).
Item ids are the chip id with the collection's year appended; `items.parquet`
also lists each chip's quarterly imagery items, which the join leaves out. `assets` is a struct, so
`DESCRIBE SELECT assets.* FROM read_parquet(...)` lists what a given
collection's chips carry.

To look before you query, open the [data
browser](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/catalog.json).
It renders the collections, their chip footprints and the map styles each one
ships; the Browse column above opens a single collection in it.

## Splits across collections

![Chip locations of every collection, coloured by their admin2 split: train green, validation orange, test purple](https://data.source.coop/ftw/benchmark-data/chips/thumbnail.webp)

Collections don't have their own splits, except the five `wri_trazo_ml` years,
which keep the split their source defines (`ftw:split` on their items, `split` in
their chips file).
[`chips.parquet`](https://data.source.coop/ftw/benchmark-data/chips/chips.parquet), in the
[all-chips collection](https://source.coop/ftw/benchmark-data/chips), lists
every chip of every collection with one column per split scheme:

- `split_legacy`: the split each collection published before this table existed,
  chosen per collection, so a location in several collections (other years of a
  country, or overlapping regions) can be test in one and train in another. Frozen:
  every rebuild of the table carries it over from the previous one, and chips added
  since have none.
- `split_predefined`: the source's split, for collections whose source defines one.
- `split_hash_v1`: one split per location in every collection, from a stable hash of
  the chip's 3x3 block of grid cells (80 / 10 / 10 overall). Use it to train and test
  across collections without a location on both sides.
- `split_admin2_v1`: whole admin2 areas (`unit_admin2_v1`), balanced to 80 / 10 / 10
  within each country, so every country with three areas or more without presence-only
  chips has all three splits, and no area is on both sides. An area with any chip from a presence-only collection
  is train, since presence-only labels can't be scored; countries whose chips are all
  presence-only (India and most of Africa) are train only.

Each row also has the chip's `dataset`, `group` (its group folder: the harmonized source, or
`background`), `id`, `block`
(its 3x3 block of grid cells), `unit_admin2_v1`, its
`admin0_iso3`, `admin0_name`, `admin1_name` and `admin2_name`, and the collection's
`license`, `license_url` and `license_category`
(`public-domain`, `attribution` and `share-alike` allow any use, including commercial;
then `non-commercial`, `restricted`, and `unknown` where the terms aren't clear yet),
`presence_only`, and `background` (true for a chip of a background collection: a grid
cell without fields, whose masks are all 0). Counts and splits read from the table include
the background chips unless you filter on `background`.

Read one collection's rows with
`SELECT * FROM 'https://data.source.coop/ftw/benchmark-data/chips/chips.parquet' WHERE dataset = 'at_2024'`,
or the openly licensed chips with
`... WHERE license_category IN ('public-domain', 'attribution', 'share-alike')`.

[`chips.pmtiles`](https://data.source.coop/ftw/benchmark-data/chips/chips.pmtiles) maps one
polygon per location from zoom 7, with its `split_admin2_v1`, `split_hash_v1`, whether
any of its collections is presence-only, and whether its collections'
`split_legacy` values disagree there (`legacy_conflict`). Below zoom 7 its
`overview_train`, `overview_val` and `overview_test` layers cluster each split's chip centres separately, each cluster counting
its locations. [Open it in a map viewer](https://pmtiles.io/#url=https://data.source.coop/ftw/benchmark-data/chips/chips.pmtiles),
or use the [MapLibre style](https://data.source.coop/ftw/benchmark-data/chips/styles/split-admin2.json)
the image above is rendered from: train green, validation orange, test purple. From zoom
7, chips are filled by `split_admin2_v1`, paler where a collection is presence-only, and
outlined in red where their `split_legacy` values disagree.

## What a chip carries

Every chip is a STAC item on the FTW grid, so a cell id is the same square of
ground in every collection. Masks are 2.5 m (800×800 for a 2 km chip), with
boundary lines one to two pixels (2.5–5 m) wide, so you can dilate them to taste;
imagery is 10 m on the same footprint. Each chip carries:

- **Instance masks** — one integer label per field polygon, for instance
  segmentation.
- **Semantic masks** — 2-class (field / not field) and 3-class (interior /
  boundary / not field), the two semantic label forms the FTW paper benchmarks.
- **DECODE masks** — a boundary mask and a normalized distance-to-boundary map,
  after [Waldner et al. (2021)](https://doi.org/10.3390/rs13112197). A distance
  surface lets a watershed separate touching fields that a binary extent mask
  merges into one. New in 2.0.
- **Field outlines** — `<item_id>_fields.parquet` (asset `field_boundaries`): the
  fields cut to the chip, in the masks' CRS, with every column of the fields file.
- **Administrative names** — `ftw:admin0_iso3`, `ftw:admin0_name`,
  `ftw:admin1_name` and `ftw:admin2_name`: the country and the first- and
  second-level units containing the chip's centre (or, when its centre is in
  none, overlapping it most), from
  [FAO GAUL 2024](https://source.coop/nlebovits/gaul-l2-admin). Empty where GAUL has
  no name for the unit or no unit there, as on some coasts and islands.
- **Field coverage**, the share of the chip's area that is mapped field, and —
  where the harmonized source carries
  [EuroCrops HCAT](https://github.com/maja601/EuroCrops) codes — the crop
  composition of the fields inside it.
- **Sentinel-2 imagery**: the four quarterly cloudless mosaics (Q1-Q4) of the
  collection's own year, assets `q1_image` to `q4_image`, each a four-band
  GeoTIFF (red, green, blue, NIR; 10 m) clipped to the chip's mask footprint and
  published as a child item alongside the chip. Every chip has all four. Pixels a
  quarter's mosaic has no data for are nodata (-32768), and the chip records each
  quarter's share of them in `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct`.

## What a collection carries

Alongside the chip items, each collection publishes the tables the chips were
cut from and a mirror of the items themselves:

- `<id>_fields.parquet`, the field polygons used, and
  `<id>_boundary_lines.parquet`, their boundaries as lines.
- `<id>_chips.parquet`: every chip with its footprint, field coverage, admin
  names and, where the source carries HCAT codes, its dominant crop. It has no
  split, except in the `wri_trazo_ml` years; the splits are in the all-chips
  collection's `chips.parquet`.
- `<id>_field_embeddings.parquet`: one row per field of `<id>_fields.parquet`,
  keyed by `id`. For each product it holds the mean (`<product>_mean`) and
  standard deviation (`<product>_std`) of every embedding dimension over the
  field's 10 m pixels, as 64-value float lists, and the pixels used
  (`<product>_pixels`); `pixels` and `pixel_rule` say which pixels the field took
  (centre inside it, or every pixel it touches for a field too small to hold
  one). The products are
  [AlphaEarth Foundations](https://source.coop/tge-labs/aef) (`aef_mean`,
  `aef_std`, `aef_pixels`; CC-BY-4.0) and
  [OlmoEarth v1.3](https://source.coop/olmoearth/olmoearth-v1-3-embeddings)
  (`olmoearth_mean`, `olmoearth_std`, `olmoearth_pixels`; its first 64 of 128
  dimensions, under the
  [OlmoEarth Artifact License](https://data.source.coop/olmoearth/olmoearth-v1-3-embeddings/LICENSE.txt),
  whose use restrictions apply to anything derived from those columns).
- `items.parquet`: the stac-geoparquet mirror the quick start queries.
- `chips.pmtiles` and `fields.pmtiles`, with ready-made map styles under
  `styles/`, for looking at a collection before training on it.
- `README.md`, `AGENTS.md`, `llms.txt` and a thumbnail. A collection's README
  carries the numbers measured for that collection — the field-coverage
  distribution, crop shares and imagery; its agent guide
  documents every column and ships worked queries with their results.

## Limitations

Worth reading before publishing a number from this benchmark.

- **Labels are declarations, not observations.** Masks come from parcels
  declared for one year, and the declaration year differs between collections.
  Parcels subdivided, merged or reshaped after that declaration are not
  reflected.
- **Empty means unmapped, not fieldless.** Area inside a chip with no polygon
  may be a field nobody declared. Chips on the edge of a source dataset may be
  only partly covered by it.
- **Field coverage is skewed.** Filter on `ftw:field_coverage_pct` when sparse
  chips would distort an evaluation; each collection's README gives its own
  distribution.
- **Respect the splits.** `split_hash_v1` and `split_admin2_v1` are spatially
  blocked and give a location the same split in every collection. Resampling
  chips at random, or pooling collections under `split_legacy`, leaks information
  between train and test.
- **Imagery can have gaps.** Where every scene of a quarter was cloudy, its
  mosaic has no data; those pixels are kept as nodata (-32768) rather than the
  chip being dropped. Filter on `ftw:q1_nodata_pct` to `ftw:q4_nodata_pct` when
  that matters. The imagery is always from the collection's own year, never a
  neighbouring one.

## Compared with Fields of the World 1.0

Version 1.0 remains published, unchanged, at
[kerner-lab/fields-of-the-world](https://source.coop/kerner-lab/fields-of-the-world):
24 countries, some 70,000 chips and 1.6 million field polygons, one zipped
folder per country. Version 2 is a rebuild rather than a re-release. It cuts
every collection from the harmonized field boundary catalog instead of a
one-off per-country conversion, so a collection can be regenerated when its
source publishes a new edition; it adds the DECODE boundary and distance masks,
per-chip field outlines, per-field embeddings and splits that hold across
collections; and it publishes the chips as STAC with a queryable item mirror
rather than folders of files.

Version 2 is still being built out and does not yet cover everything 1.0 does —
the collections table above is the whole of it. Use 1.0 for anything version 2
has not published yet.

## Versioning

This edition is `2.0.0-alpha.1`. While it is in alpha, collections are updated
in place: a rebuild replaces the published files at the same URLs, and the
`updated` stamp in a collection's `collection.json` says when that last
happened. Treat any collection here as a moving target until 2.0.0 is released.

## License

There is no single license for this catalog. Each collection carries the
license of the field boundary data it was cut from — the Field polygon license column above,
and the collection's own page — and the masks derived from those boundaries are
published under the same terms as their source. Check the collection you intend
to use before redistributing it or the models trained on it. Sentinel-2 imagery
is Copernicus data, free and open.

## Citation

If you use this data in published work, please cite the benchmark paper and
name the release you used.

```bibtex
@article{kerner2025fields,
  title   = {Fields of The World: A Machine Learning Benchmark Dataset for Global Agricultural Field Boundary Segmentation},
  author  = {Kerner, Hannah and Chaudhari, Snehal and Ghosh, Aninda and Robinson, Caleb and Ahmad, Adeel and Choi, Eddie and Jacobs, Nathan and Holmes, Chris and Mohr, Matthias and Dodhia, Rahul and Lavista Ferres, Juan M and Marcus, Jennifer},
  journal = {Proceedings of the AAAI Conference on Artificial Intelligence},
  volume  = {39},
  number  = {27},
  pages   = {28151--28159},
  year    = {2025},
  doi     = {10.1609/aaai.v39i27.35034},
  url     = {https://ojs.aaai.org/index.php/AAAI/article/view/35034}
}
```

For the data itself: *Fields of the World Benchmark Data*, version
`2.0.0-alpha.1`, [Source Cooperative](https://source.coop/ftw/benchmark-data),
accessed *YYYY-MM-DD*. Collections are updated in place while in alpha, so
record the date you took them, and the `updated` stamp of each collection you
used.

## Contact

Open an
[issue](https://github.com/fieldsoftheworld/benchmark-data-catalog/issues) for a
problem with the data or a request for a country. Agents should start from the
[agent guide](https://source.coop/ftw/benchmark-data/AGENTS.md), the
machine-readable tour of the same material;
[llms.txt](https://data.source.coop/ftw/benchmark-data/llms.txt) is the short
index.
