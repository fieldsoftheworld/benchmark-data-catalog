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
**180 collections · 3,092,274 chips · 296,238,357 field polygons**

| Thumbnail | Collection | Chips | Imagery | Field polygon license | Source | Browse |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="https://data.source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021/thumbnail.webp" alt="Cambodia/Vietnam (AI4SF) — 2021" width="120"> | [Cambodia/Vietnam (AI4SF) — 2021](https://source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021) | 797 | 797 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ai4sf_ml](https://source.coop/ftw/harmonized-field-data/ai4sf_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2018/thumbnail.webp" alt="Austria — 2018" width="120"> | [Austria — 2018](https://source.coop/ftw/benchmark-data/at/at_2018) | 14,648 | 14,648 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2019/thumbnail.webp" alt="Austria — 2019" width="120"> | [Austria — 2019](https://source.coop/ftw/benchmark-data/at/at_2019) | 14,646 | 14,646 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2020/thumbnail.webp" alt="Austria — 2020" width="120"> | [Austria — 2020](https://source.coop/ftw/benchmark-data/at/at_2020) | 14,651 | 14,651 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2021/thumbnail.webp" alt="Austria — 2021" width="120"> | [Austria — 2021](https://source.coop/ftw/benchmark-data/at/at_2021) | 14,661 | 14,661 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2022/thumbnail.webp" alt="Austria — 2022" width="120"> | [Austria — 2022](https://source.coop/ftw/benchmark-data/at/at_2022) | 14,628 | 14,628 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2023/thumbnail.webp" alt="Austria — 2023" width="120"> | [Austria — 2023](https://source.coop/ftw/benchmark-data/at/at_2023) | 14,639 | 14,639 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2024/thumbnail.webp" alt="Austria — 2024" width="120"> | [Austria — 2024](https://source.coop/ftw/benchmark-data/at/at_2024) | 14,652 | 14,652 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/at/at_2025/thumbnail.webp" alt="Austria — 2025" width="120"> | [Austria — 2025](https://source.coop/ftw/benchmark-data/at/at_2025) | 14,671 | 14,671 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/at](https://source.coop/ftw/harmonized-field-data/at) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/at/at_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018/thumbnail.webp" alt="Belgium, Flanders — 2018" width="120"> | [Belgium, Flanders — 2018](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018) | 2,939 | 2,939 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019/thumbnail.webp" alt="Belgium, Flanders — 2019" width="120"> | [Belgium, Flanders — 2019](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019) | 2,945 | 2,945 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020/thumbnail.webp" alt="Belgium, Flanders — 2020" width="120"> | [Belgium, Flanders — 2020](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020) | 2,941 | 2,941 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021/thumbnail.webp" alt="Belgium, Flanders — 2021" width="120"> | [Belgium, Flanders — 2021](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021) | 2,943 | 2,943 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022/thumbnail.webp" alt="Belgium, Flanders — 2022" width="120"> | [Belgium, Flanders — 2022](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022) | 2,946 | 2,946 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023/thumbnail.webp" alt="Belgium, Flanders — 2023" width="120"> | [Belgium, Flanders — 2023](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023) | 2,948 | 2,948 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024/thumbnail.webp" alt="Belgium, Flanders — 2024" width="120"> | [Belgium, Flanders — 2024](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024) | 2,949 | 2,949 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025/thumbnail.webp" alt="Belgium, Flanders — 2025" width="120"> | [Belgium, Flanders — 2025](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025) | 2,945 | 2,945 stored | [Modellicentie voor gratis hergebruik v1.0](https://data.vlaanderen.be/id/licentie/modellicentie-gratis-hergebruik/v1.0) | [harmonized/be_vlg](https://source.coop/ftw/harmonized-field-data/be_vlg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/be_wal/be_wal_2022/thumbnail.webp" alt="Belgium, Wallonia — 2022" width="120"> | [Belgium, Wallonia — 2022](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) | 3,607 | 3,607 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/be_wal](https://source.coop/ftw/harmonized-field-data/be_wal) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/be_wal/be_wal_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2021/thumbnail.webp" alt="Bulgaria — 2021" width="120"> | [Bulgaria — 2021](https://source.coop/ftw/benchmark-data/bg/bg_2021) | 18,076 | 18,076 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2022/thumbnail.webp" alt="Bulgaria — 2022" width="120"> | [Bulgaria — 2022](https://source.coop/ftw/benchmark-data/bg/bg_2022) | 18,123 | 18,123 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2023/thumbnail.webp" alt="Bulgaria — 2023" width="120"> | [Bulgaria — 2023](https://source.coop/ftw/benchmark-data/bg/bg_2023) | 17,846 | 17,846 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2024/thumbnail.webp" alt="Bulgaria — 2024" width="120"> | [Bulgaria — 2024](https://source.coop/ftw/benchmark-data/bg/bg_2024) | 18,225 | 18,225 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/bg/bg_2025/thumbnail.webp" alt="Bulgaria — 2025" width="120"> | [Bulgaria — 2025](https://source.coop/ftw/benchmark-data/bg/bg_2025) | 18,292 | 18,292 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/bg](https://source.coop/ftw/harmonized-field-data/bg) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/bg/bg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/thumbnail.webp" alt="West Bahia, Brazil — 2020" width="120"> | [West Bahia, Brazil — 2020](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020) | 1,171 | 1,171 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/br_ba_lem](https://source.coop/ftw/harmonized-field-data/br_ba_lem) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ag_2025/thumbnail.webp" alt="Switzerland, Aargau — 2025" width="120"> | [Switzerland, Aargau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ag_2025) | 346 | 346 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ag_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ai_2025/thumbnail.webp" alt="Switzerland, Appenzell Innerrhoden — 2025" width="120"> | [Switzerland, Appenzell Innerrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ai_2025) | 14 | 14 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ai_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ar_2025/thumbnail.webp" alt="Switzerland, Appenzell Ausserrhoden — 2025" width="120"> | [Switzerland, Appenzell Ausserrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ar_2025) | 34 | 34 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ar_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_be_2025/thumbnail.webp" alt="Switzerland, Bern — 2025" width="120"> | [Switzerland, Bern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_be_2025) | 1,061 | 1,061 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_be_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_bl_2025/thumbnail.webp" alt="Switzerland, Basel-Landschaft — 2025" width="120"> | [Switzerland, Basel-Landschaft — 2025](https://source.coop/ftw/benchmark-data/ch/ch_bl_2025) | 142 | 142 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_bl_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_fr_2025/thumbnail.webp" alt="Switzerland, Fribourg — 2025" width="120"> | [Switzerland, Fribourg — 2025](https://source.coop/ftw/benchmark-data/ch/ch_fr_2025) | 363 | 363 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_fr_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ge_2025/thumbnail.webp" alt="Switzerland, Geneva — 2025" width="120"> | [Switzerland, Geneva — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ge_2025) | 44 | 44 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ge_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ju_2025/thumbnail.webp" alt="Switzerland, Jura — 2025" width="120"> | [Switzerland, Jura — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ju_2025) | 179 | 179 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ju_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_lu_2025/thumbnail.webp" alt="Switzerland, Luzern — 2025" width="120"> | [Switzerland, Luzern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_lu_2025) | 354 | 354 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_lu_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sg_2025/thumbnail.webp" alt="Switzerland, St. Gallen — 2025" width="120"> | [Switzerland, St. Gallen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sg_2025) | 339 | 339 stored | [Restricted use (Nutzungsbedingungen für Geodaten des Kantons St.Gallen)](https://www.sg.ch/bauen/geoinformation/datenbezug/agb.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sh_2025/thumbnail.webp" alt="Switzerland, Schaffhausen — 2025" width="120"> | [Switzerland, Schaffhausen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sh_2025) | 44 | 44 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_so_2025/thumbnail.webp" alt="Switzerland, Solothurn — 2025" width="120"> | [Switzerland, Solothurn — 2025](https://source.coop/ftw/benchmark-data/ch/ch_so_2025) | 193 | 193 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_so_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_sz_2025/thumbnail.webp" alt="Switzerland, Schwyz — 2025" width="120"> | [Switzerland, Schwyz — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sz_2025) | 139 | 139 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_sz_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_tg_2025/thumbnail.webp" alt="Switzerland, Thurgau — 2025" width="120"> | [Switzerland, Thurgau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_tg_2025) | 187 | 187 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_tg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_ur_2025/thumbnail.webp" alt="Switzerland, Uri — 2025" width="120"> | [Switzerland, Uri — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ur_2025) | 15 | 15 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_ur_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_vs_2025/thumbnail.webp" alt="Switzerland, Valais — 2025" width="120"> | [Switzerland, Valais — 2025](https://source.coop/ftw/benchmark-data/ch/ch_vs_2025) | 145 | 145 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_vs_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_zg_2025/thumbnail.webp" alt="Switzerland, Zug — 2025" width="120"> | [Switzerland, Zug — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zg_2025) | 32 | 32 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_zg_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ch/ch_zh_2025/thumbnail.webp" alt="Switzerland, Zürich — 2025" width="120"> | [Switzerland, Zürich — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zh_2025) | 423 | 423 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/ch](https://source.coop/ftw/harmonized-field-data/ch) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ch/ch_zh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2019/thumbnail.webp" alt="Czechia — 2019" width="120"> | [Czechia — 2019](https://source.coop/ftw/benchmark-data/cz/cz_2019) | 14,444 | 14,444 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2020/thumbnail.webp" alt="Czechia — 2020" width="120"> | [Czechia — 2020](https://source.coop/ftw/benchmark-data/cz/cz_2020) | 14,576 | 14,576 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2021/thumbnail.webp" alt="Czechia — 2021" width="120"> | [Czechia — 2021](https://source.coop/ftw/benchmark-data/cz/cz_2021) | 14,572 | 14,572 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2022/thumbnail.webp" alt="Czechia — 2022" width="120"> | [Czechia — 2022](https://source.coop/ftw/benchmark-data/cz/cz_2022) | 14,604 | 14,604 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2023/thumbnail.webp" alt="Czechia — 2023" width="120"> | [Czechia — 2023](https://source.coop/ftw/benchmark-data/cz/cz_2023) | 15,060 | 15,060 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2024/thumbnail.webp" alt="Czechia — 2024" width="120"> | [Czechia — 2024](https://source.coop/ftw/benchmark-data/cz/cz_2024) | 15,064 | 15,064 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/cz/cz_2025/thumbnail.webp" alt="Czechia — 2025" width="120"> | [Czechia — 2025](https://source.coop/ftw/benchmark-data/cz/cz_2025) | 14,836 | 14,836 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/cz](https://source.coop/ftw/harmonized-field-data/cz) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/cz/cz_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_nds/de_nds_2025/thumbnail.webp" alt="Germany, Lower Saxony/Bremen/Hamburg — 2025" width="120"> | [Germany, Lower Saxony/Bremen/Hamburg — 2025](https://source.coop/ftw/benchmark-data/de_nds/de_nds_2025) | 10,891 | 10,891 stored | [DL-DE-BY-2.0](https://spdx.org/licenses/DL-DE-BY-2.0.html) | [harmonized/de_nds](https://source.coop/ftw/harmonized-field-data/de_nds) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_nds/de_nds_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2023/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2023" width="120"> | [Germany, Schleswig-Holstein — 2023](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2023) | 3,452 | 3,452 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2024/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2024" width="120"> | [Germany, Schleswig-Holstein — 2024](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2024) | 3,451 | 3,451 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/de_sh/de_sh_2025/thumbnail.webp" alt="Germany, Schleswig-Holstein — 2025" width="120"> | [Germany, Schleswig-Holstein — 2025](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2025) | 3,451 | 3,451 stored | [DL-DE-ZERO-2.0](https://spdx.org/licenses/DL-DE-ZERO-2.0.html) | [harmonized/de_sh](https://source.coop/ftw/harmonized-field-data/de_sh) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/de_sh/de_sh_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2017/thumbnail.webp" alt="Denmark — 2017" width="120"> | [Denmark — 2017](https://source.coop/ftw/benchmark-data/dk/dk_2017) | 9,762 | 9,762 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2018/thumbnail.webp" alt="Denmark — 2018" width="120"> | [Denmark — 2018](https://source.coop/ftw/benchmark-data/dk/dk_2018) | 9,735 | 9,735 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2019/thumbnail.webp" alt="Denmark — 2019" width="120"> | [Denmark — 2019](https://source.coop/ftw/benchmark-data/dk/dk_2019) | 9,731 | 9,731 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2020/thumbnail.webp" alt="Denmark — 2020" width="120"> | [Denmark — 2020](https://source.coop/ftw/benchmark-data/dk/dk_2020) | 9,727 | 9,727 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2021/thumbnail.webp" alt="Denmark — 2021" width="120"> | [Denmark — 2021](https://source.coop/ftw/benchmark-data/dk/dk_2021) | 9,721 | 9,721 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2022/thumbnail.webp" alt="Denmark — 2022" width="120"> | [Denmark — 2022](https://source.coop/ftw/benchmark-data/dk/dk_2022) | 9,712 | 9,712 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2023/thumbnail.webp" alt="Denmark — 2023" width="120"> | [Denmark — 2023](https://source.coop/ftw/benchmark-data/dk/dk_2023) | 9,703 | 9,703 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2024/thumbnail.webp" alt="Denmark — 2024" width="120"> | [Denmark — 2024](https://source.coop/ftw/benchmark-data/dk/dk_2024) | 9,745 | 9,745 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/dk/dk_2025/thumbnail.webp" alt="Denmark — 2025" width="120"> | [Denmark — 2025](https://source.coop/ftw/benchmark-data/dk/dk_2025) | 9,713 | 9,713 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/dk](https://source.coop/ftw/harmonized-field-data/dk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/dk/dk_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021/thumbnail.webp" alt="Lithuania (EuroCrops) — 2021" width="120"> | [Lithuania (EuroCrops) — 2021](https://source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021) | 13,610 | 13,610 stored | [CC-BY-SA-4.0](https://spdx.org/licenses/CC-BY-SA-4.0.html) | [harmonized/ec_lt](https://source.coop/ftw/harmonized-field-data/ec_lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2017/thumbnail.webp" alt="Estonia — 2017" width="120"> | [Estonia — 2017](https://source.coop/ftw/benchmark-data/ee/ee_2017) | 7,745 | 7,745 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2018/thumbnail.webp" alt="Estonia — 2018" width="120"> | [Estonia — 2018](https://source.coop/ftw/benchmark-data/ee/ee_2018) | 7,765 | 7,765 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2019/thumbnail.webp" alt="Estonia — 2019" width="120"> | [Estonia — 2019](https://source.coop/ftw/benchmark-data/ee/ee_2019) | 7,787 | 7,787 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2020/thumbnail.webp" alt="Estonia — 2020" width="120"> | [Estonia — 2020](https://source.coop/ftw/benchmark-data/ee/ee_2020) | 7,807 | 7,807 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2021/thumbnail.webp" alt="Estonia — 2021" width="120"> | [Estonia — 2021](https://source.coop/ftw/benchmark-data/ee/ee_2021) | 7,853 | 7,853 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2022/thumbnail.webp" alt="Estonia — 2022" width="120"> | [Estonia — 2022](https://source.coop/ftw/benchmark-data/ee/ee_2022) | 7,871 | 7,871 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2023/thumbnail.webp" alt="Estonia — 2023" width="120"> | [Estonia — 2023](https://source.coop/ftw/benchmark-data/ee/ee_2023) | 7,606 | 7,606 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ee/ee_2024/thumbnail.webp" alt="Estonia — 2024" width="120"> | [Estonia — 2024](https://source.coop/ftw/benchmark-data/ee/ee_2024) | 7,562 | 7,562 stored | [CC-BY-SA-3.0](https://spdx.org/licenses/CC-BY-SA-3.0.html) | [harmonized/ee](https://source.coop/ftw/harmonized-field-data/ee) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ee/ee_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es/es_2025/thumbnail.webp" alt="Spain, wall to wall — 2025" width="120"> | [Spain, wall to wall — 2025](https://source.coop/ftw/benchmark-data/es/es_2025) | 53,389 | 53,389 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es](https://source.coop/ftw/harmonized-field-data/es) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es/es_po_2025/thumbnail.webp" alt="Spain, presence only — 2025" width="120"> | [Spain, presence only — 2025](https://source.coop/ftw/benchmark-data/es/es_po_2025) | 29,795 | 29,795 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es](https://source.coop/ftw/harmonized-field-data/es) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es/es_po_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/thumbnail.webp" alt="Spain, Catalonia — 2024" width="120"> | [Spain, Catalonia — 2024](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024) | 5,814 | 5,814 stored | [Llicència oberta d'ús d'informació - Catalunya](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/) | [harmonized/es_cat](https://source.coop/ftw/harmonized-field-data/es_cat) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_cat/es_cat_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_cm/es_cm_2024/thumbnail.webp" alt="Spain, Castilla-La Mancha — 2024" width="120"> | [Spain, Castilla-La Mancha — 2024](https://source.coop/ftw/benchmark-data/es_cm/es_cm_2024) | 18,003 | 18,003 stored | [CC-BY-SA-4.0](https://spdx.org/licenses/CC-BY-SA-4.0.html) | [harmonized/es_cm](https://source.coop/ftw/harmonized-field-data/es_cm) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_cm/es_cm_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_ib/es_ib_2024/thumbnail.webp" alt="Spain, Balearic Islands — 2024" width="120"> | [Spain, Balearic Islands — 2024](https://source.coop/ftw/benchmark-data/es_ib/es_ib_2024) | 855 | 855 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es_ib](https://source.coop/ftw/harmonized-field-data/es_ib) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_ib/es_ib_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/es_vc/es_vc_2024/thumbnail.webp" alt="Spain, Valencian Community — 2024" width="120"> | [Spain, Valencian Community — 2024](https://source.coop/ftw/benchmark-data/es_vc/es_vc_2024) | 4,964 | 4,964 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/es_vc](https://source.coop/ftw/harmonized-field-data/es_vc) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/es_vc/es_vc_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2020/thumbnail.webp" alt="Finland — 2020" width="120"> | [Finland — 2020](https://source.coop/ftw/benchmark-data/fi/fi_2020) | 37,465 | 37,465 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2021/thumbnail.webp" alt="Finland — 2021" width="120"> | [Finland — 2021](https://source.coop/ftw/benchmark-data/fi/fi_2021) | 37,162 | 37,162 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2022/thumbnail.webp" alt="Finland — 2022" width="120"> | [Finland — 2022](https://source.coop/ftw/benchmark-data/fi/fi_2022) | 37,146 | 37,146 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2023/thumbnail.webp" alt="Finland — 2023" width="120"> | [Finland — 2023](https://source.coop/ftw/benchmark-data/fi/fi_2023) | 36,695 | 36,695 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2024/thumbnail.webp" alt="Finland — 2024" width="120"> | [Finland — 2024](https://source.coop/ftw/benchmark-data/fi/fi_2024) | 36,004 | 36,004 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fi/fi_2025/thumbnail.webp" alt="Finland — 2025" width="120"> | [Finland — 2025](https://source.coop/ftw/benchmark-data/fi/fi_2025) | 35,612 | 35,612 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/fi](https://source.coop/ftw/harmonized-field-data/fi) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fi/fi_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2017/thumbnail.webp" alt="France — 2017" width="120"> | [France — 2017](https://source.coop/ftw/benchmark-data/fr/fr_2017) | 122,327 | 122,327 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2018/thumbnail.webp" alt="France — 2018" width="120"> | [France — 2018](https://source.coop/ftw/benchmark-data/fr/fr_2018) | 122,276 | 122,276 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2019/thumbnail.webp" alt="France — 2019" width="120"> | [France — 2019](https://source.coop/ftw/benchmark-data/fr/fr_2019) | 122,369 | 122,369 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2020/thumbnail.webp" alt="France — 2020" width="120"> | [France — 2020](https://source.coop/ftw/benchmark-data/fr/fr_2020) | 122,390 | 122,390 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2021/thumbnail.webp" alt="France — 2021" width="120"> | [France — 2021](https://source.coop/ftw/benchmark-data/fr/fr_2021) | 122,467 | 122,467 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2022/thumbnail.webp" alt="France — 2022" width="120"> | [France — 2022](https://source.coop/ftw/benchmark-data/fr/fr_2022) | 122,430 | 122,430 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2023/thumbnail.webp" alt="France — 2023" width="120"> | [France — 2023](https://source.coop/ftw/benchmark-data/fr/fr_2023) | 122,313 | 122,313 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/fr/fr_2024/thumbnail.webp" alt="France — 2024" width="120"> | [France — 2024](https://source.coop/ftw/benchmark-data/fr/fr_2024) | 122,309 | 122,309 stored | [Open Licence 2.0 (Licence Ouverte 2.0)](https://etalab.gouv.fr/licence-ouverte-open-licence) | [harmonized/fr](https://source.coop/ftw/harmonized-field-data/fr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/fr/fr_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2017/thumbnail.webp" alt="GloCAB — 2017" width="120"> | [GloCAB — 2017](https://source.coop/ftw/benchmark-data/glocab/glocab_2017) | 6,067 | 6,067 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2018/thumbnail.webp" alt="GloCAB — 2018" width="120"> | [GloCAB — 2018](https://source.coop/ftw/benchmark-data/glocab/glocab_2018) | 598 | 598 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2019/thumbnail.webp" alt="GloCAB — 2019" width="120"> | [GloCAB — 2019](https://source.coop/ftw/benchmark-data/glocab/glocab_2019) | 5,010 | 5,010 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/glocab/glocab_2020/thumbnail.webp" alt="GloCAB — 2020" width="120"> | [GloCAB — 2020](https://source.coop/ftw/benchmark-data/glocab/glocab_2020) | 12,559 | 12,559 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/glocab](https://source.coop/ftw/harmonized-field-data/glocab) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/glocab/glocab_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2017/thumbnail.webp" alt="Croatia — 2017" width="120"> | [Croatia — 2017](https://source.coop/ftw/benchmark-data/hr/hr_2017) | 9,676 | 9,676 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2018/thumbnail.webp" alt="Croatia — 2018" width="120"> | [Croatia — 2018](https://source.coop/ftw/benchmark-data/hr/hr_2018) | 9,704 | 9,704 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2019/thumbnail.webp" alt="Croatia — 2019" width="120"> | [Croatia — 2019](https://source.coop/ftw/benchmark-data/hr/hr_2019) | 9,724 | 9,724 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2020/thumbnail.webp" alt="Croatia — 2020" width="120"> | [Croatia — 2020](https://source.coop/ftw/benchmark-data/hr/hr_2020) | 9,703 | 9,703 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2021/thumbnail.webp" alt="Croatia — 2021" width="120"> | [Croatia — 2021](https://source.coop/ftw/benchmark-data/hr/hr_2021) | 9,734 | 9,734 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2022/thumbnail.webp" alt="Croatia — 2022" width="120"> | [Croatia — 2022](https://source.coop/ftw/benchmark-data/hr/hr_2022) | 9,715 | 9,715 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2023/thumbnail.webp" alt="Croatia — 2023" width="120"> | [Croatia — 2023](https://source.coop/ftw/benchmark-data/hr/hr_2023) | 9,680 | 9,680 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/hr/hr_2024/thumbnail.webp" alt="Croatia — 2024" width="120"> | [Croatia — 2024](https://source.coop/ftw/benchmark-data/hr/hr_2024) | 9,646 | 9,646 stored | [No conditions to access and use (INSPIRE)](http://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/hr](https://source.coop/ftw/harmonized-field-data/hr) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/hr/hr_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2022/thumbnail.webp" alt="Ireland — 2022" width="120"> | [Ireland — 2022](https://source.coop/ftw/benchmark-data/ie/ie_2022) | 16,734 | 16,734 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2023/thumbnail.webp" alt="Ireland — 2023" width="120"> | [Ireland — 2023](https://source.coop/ftw/benchmark-data/ie/ie_2023) | 16,762 | 16,762 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/ie/ie_2024/thumbnail.webp" alt="Ireland — 2024" width="120"> | [Ireland — 2024](https://source.coop/ftw/benchmark-data/ie/ie_2024) | 16,757 | 16,757 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/ie](https://source.coop/ftw/harmonized-field-data/ie) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/ie/ie_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020/thumbnail.webp" alt="India 10k — 2020" width="120"> | [India 10k — 2020](https://source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020) | 2,411 | 2,411 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/in_10k_ml](https://source.coop/ftw/harmonized-field-data/in_10k_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2018/thumbnail.webp" alt="Italy, Tuscany — 2018" width="120"> | [Italy, Tuscany — 2018](https://source.coop/ftw/benchmark-data/it_1/it_1_2018) | 4,515 | 4,515 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2019/thumbnail.webp" alt="Italy, Tuscany — 2019" width="120"> | [Italy, Tuscany — 2019](https://source.coop/ftw/benchmark-data/it_1/it_1_2019) | 4,713 | 4,713 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2020/thumbnail.webp" alt="Italy, Tuscany — 2020" width="120"> | [Italy, Tuscany — 2020](https://source.coop/ftw/benchmark-data/it_1/it_1_2020) | 4,673 | 4,673 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/it_1/it_1_2022/thumbnail.webp" alt="Italy, Tuscany — 2022" width="120"> | [Italy, Tuscany — 2022](https://source.coop/ftw/benchmark-data/it_1/it_1_2022) | 4,679 | 4,679 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/it_1](https://source.coop/ftw/harmonized-field-data/it_1) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/it_1/it_1_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2021/thumbnail.webp" alt="Japan — 2021" width="120"> | [Japan — 2021](https://source.coop/ftw/benchmark-data/jp/jp_2021) | 61,118 | 61,118 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2022/thumbnail.webp" alt="Japan — 2022" width="120"> | [Japan — 2022](https://source.coop/ftw/benchmark-data/jp/jp_2022) | 61,063 | 61,063 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2023/thumbnail.webp" alt="Japan — 2023" width="120"> | [Japan — 2023](https://source.coop/ftw/benchmark-data/jp/jp_2023) | 61,059 | 61,059 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/jp/jp_2024/thumbnail.webp" alt="Japan — 2024" width="120"> | [Japan — 2024](https://source.coop/ftw/benchmark-data/jp/jp_2024) | 61,045 | 61,045 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/jp](https://source.coop/ftw/harmonized-field-data/jp) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/jp/jp_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2017/thumbnail.webp" alt="Mapping Africa — 2017" width="120"> | [Mapping Africa — 2017](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2017) | 6,968 | 6,968 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2018/thumbnail.webp" alt="Mapping Africa — 2018" width="120"> | [Mapping Africa — 2018](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2018) | 7,224 | 7,224 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2019/thumbnail.webp" alt="Mapping Africa — 2019" width="120"> | [Mapping Africa — 2019](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2019) | 7,361 | 7,361 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2020/thumbnail.webp" alt="Mapping Africa — 2020" width="120"> | [Mapping Africa — 2020](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2020) | 7,768 | 7,768 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2021/thumbnail.webp" alt="Mapping Africa — 2021" width="120"> | [Mapping Africa — 2021](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2021) | 7,141 | 7,141 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2022/thumbnail.webp" alt="Mapping Africa — 2022" width="120"> | [Mapping Africa — 2022](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2022) | 7,263 | 7,263 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lacuna/lacuna_2023/thumbnail.webp" alt="Mapping Africa — 2023" width="120"> | [Mapping Africa — 2023](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2023) | 6,971 | 6,971 stored | [Non-commercial use only (Planet NICFI Participant License Agreement 2024)](https://go.planet.com/nicfi-pla-2024) | [harmonized/lacuna](https://source.coop/ftw/harmonized-field-data/lacuna) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lacuna/lacuna_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lt/lt_2024/thumbnail.webp" alt="Lithuania — 2024" width="120"> | [Lithuania — 2024](https://source.coop/ftw/benchmark-data/lt/lt_2024) | 14,270 | 14,270 stored | [Non-commercial use only (National Paying Agency, Lithuania)](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B7AF3F5B2-DC58-4EC5-916C-813E994B2DCF%7D) | [harmonized/lt](https://source.coop/ftw/harmonized-field-data/lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lt/lt_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lt/lt_2025/thumbnail.webp" alt="Lithuania — 2025" width="120"> | [Lithuania — 2025](https://source.coop/ftw/benchmark-data/lt/lt_2025) | 14,287 | 14,287 stored | [Non-commercial use only (National Paying Agency, Lithuania)](https://www.geoportal.lt/metadata-catalog/catalog/search/resource/details.page?uuid=%7B7AF3F5B2-DC58-4EC5-916C-813E994B2DCF%7D) | [harmonized/lt](https://source.coop/ftw/harmonized-field-data/lt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lt/lt_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2017/thumbnail.webp" alt="Latvia — 2017" width="120"> | [Latvia — 2017](https://source.coop/ftw/benchmark-data/lv/lv_2017) | 13,070 | 13,070 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2018/thumbnail.webp" alt="Latvia — 2018" width="120"> | [Latvia — 2018](https://source.coop/ftw/benchmark-data/lv/lv_2018) | 13,081 | 13,081 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2019/thumbnail.webp" alt="Latvia — 2019" width="120"> | [Latvia — 2019](https://source.coop/ftw/benchmark-data/lv/lv_2019) | 13,128 | 13,128 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2020/thumbnail.webp" alt="Latvia — 2020" width="120"> | [Latvia — 2020](https://source.coop/ftw/benchmark-data/lv/lv_2020) | 13,142 | 13,142 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2021/thumbnail.webp" alt="Latvia — 2021" width="120"> | [Latvia — 2021](https://source.coop/ftw/benchmark-data/lv/lv_2021) | 13,127 | 13,127 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2022/thumbnail.webp" alt="Latvia — 2022" width="120"> | [Latvia — 2022](https://source.coop/ftw/benchmark-data/lv/lv_2022) | 13,120 | 13,120 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2023/thumbnail.webp" alt="Latvia — 2023" width="120"> | [Latvia — 2023](https://source.coop/ftw/benchmark-data/lv/lv_2023) | 13,082 | 13,082 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2024/thumbnail.webp" alt="Latvia — 2024" width="120"> | [Latvia — 2024](https://source.coop/ftw/benchmark-data/lv/lv_2024) | 13,110 | 13,110 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/lv/lv_2025/thumbnail.webp" alt="Latvia — 2025" width="120"> | [Latvia — 2025](https://source.coop/ftw/benchmark-data/lv/lv_2025) | 13,114 | 13,114 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/lv](https://source.coop/ftw/harmonized-field-data/lv) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/lv/lv_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2017/thumbnail.webp" alt="Netherlands (Crops) — 2017" width="120"> | [Netherlands (Crops) — 2017](https://source.coop/ftw/benchmark-data/nl/nl_2017) | 7,600 | 7,600 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2018/thumbnail.webp" alt="Netherlands (Crops) — 2018" width="120"> | [Netherlands (Crops) — 2018](https://source.coop/ftw/benchmark-data/nl/nl_2018) | 7,594 | 7,594 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2019/thumbnail.webp" alt="Netherlands (Crops) — 2019" width="120"> | [Netherlands (Crops) — 2019](https://source.coop/ftw/benchmark-data/nl/nl_2019) | 7,582 | 7,582 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2020/thumbnail.webp" alt="Netherlands (Crops) — 2020" width="120"> | [Netherlands (Crops) — 2020](https://source.coop/ftw/benchmark-data/nl/nl_2020) | 7,592 | 7,592 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2021/thumbnail.webp" alt="Netherlands (Crops) — 2021" width="120"> | [Netherlands (Crops) — 2021](https://source.coop/ftw/benchmark-data/nl/nl_2021) | 7,596 | 7,596 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2022/thumbnail.webp" alt="Netherlands (Crops) — 2022" width="120"> | [Netherlands (Crops) — 2022](https://source.coop/ftw/benchmark-data/nl/nl_2022) | 7,590 | 7,590 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2023/thumbnail.webp" alt="Netherlands (Crops) — 2023" width="120"> | [Netherlands (Crops) — 2023](https://source.coop/ftw/benchmark-data/nl/nl_2023) | 7,610 | 7,610 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2024/thumbnail.webp" alt="Netherlands (Crops) — 2024" width="120"> | [Netherlands (Crops) — 2024](https://source.coop/ftw/benchmark-data/nl/nl_2024) | 7,583 | 7,583 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/nl/nl_2025/thumbnail.webp" alt="Netherlands (Crops) — 2025" width="120"> | [Netherlands (Crops) — 2025](https://source.coop/ftw/benchmark-data/nl/nl_2025) | 7,574 | 7,574 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/nl](https://source.coop/ftw/harmonized-field-data/nl) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/nl/nl_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2017/thumbnail.webp" alt="Portugal — 2017" width="120"> | [Portugal — 2017](https://source.coop/ftw/benchmark-data/pt/pt_2017) | 20,100 | 20,100 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2018/thumbnail.webp" alt="Portugal — 2018" width="120"> | [Portugal — 2018](https://source.coop/ftw/benchmark-data/pt/pt_2018) | 20,159 | 20,159 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2019/thumbnail.webp" alt="Portugal — 2019" width="120"> | [Portugal — 2019](https://source.coop/ftw/benchmark-data/pt/pt_2019) | 20,402 | 20,402 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2020/thumbnail.webp" alt="Portugal — 2020" width="120"> | [Portugal — 2020](https://source.coop/ftw/benchmark-data/pt/pt_2020) | 20,105 | 20,105 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2021/thumbnail.webp" alt="Portugal — 2021" width="120"> | [Portugal — 2021](https://source.coop/ftw/benchmark-data/pt/pt_2021) | 20,401 | 20,401 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2022/thumbnail.webp" alt="Portugal — 2022" width="120"> | [Portugal — 2022](https://source.coop/ftw/benchmark-data/pt/pt_2022) | 20,435 | 20,435 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2023/thumbnail.webp" alt="Portugal — 2023" width="120"> | [Portugal — 2023](https://source.coop/ftw/benchmark-data/pt/pt_2023) | 20,075 | 20,075 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/pt/pt_2025/thumbnail.webp" alt="Portugal — 2025" width="120"> | [Portugal — 2025](https://source.coop/ftw/benchmark-data/pt/pt_2025) | 20,373 | 20,373 stored | [No conditions to access and use (INSPIRE)](https://inspire.ec.europa.eu/metadata-codelist/ConditionsApplyingToAccessAndUse/noConditionsApply) | [harmonized/pt](https://source.coop/ftw/harmonized-field-data/pt) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/pt/pt_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021/thumbnail.webp" alt="Rwanda — 2021" width="120"> | [Rwanda — 2021](https://source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021) | 72 | 72 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/rw_rwanda_ml](https://source.coop/ftw/harmonized-field-data/rw_rwanda_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2017/thumbnail.webp" alt="Sweden — 2017" width="120"> | [Sweden — 2017](https://source.coop/ftw/benchmark-data/se/se_2017) | 33,018 | 33,018 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2017/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2018/thumbnail.webp" alt="Sweden — 2018" width="120"> | [Sweden — 2018](https://source.coop/ftw/benchmark-data/se/se_2018) | 32,709 | 32,709 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2019/thumbnail.webp" alt="Sweden — 2019" width="120"> | [Sweden — 2019](https://source.coop/ftw/benchmark-data/se/se_2019) | 32,961 | 32,961 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2020/thumbnail.webp" alt="Sweden — 2020" width="120"> | [Sweden — 2020](https://source.coop/ftw/benchmark-data/se/se_2020) | 32,852 | 32,852 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2021/thumbnail.webp" alt="Sweden — 2021" width="120"> | [Sweden — 2021](https://source.coop/ftw/benchmark-data/se/se_2021) | 32,907 | 32,907 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2022/thumbnail.webp" alt="Sweden — 2022" width="120"> | [Sweden — 2022](https://source.coop/ftw/benchmark-data/se/se_2022) | 32,829 | 32,829 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2023/thumbnail.webp" alt="Sweden — 2023" width="120"> | [Sweden — 2023](https://source.coop/ftw/benchmark-data/se/se_2023) | 32,722 | 32,722 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2024/thumbnail.webp" alt="Sweden — 2024" width="120"> | [Sweden — 2024](https://source.coop/ftw/benchmark-data/se/se_2024) | 32,496 | 32,496 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/se/se_2025/thumbnail.webp" alt="Sweden — 2025" width="120"> | [Sweden — 2025](https://source.coop/ftw/benchmark-data/se/se_2025) | 32,634 | 32,634 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/se](https://source.coop/ftw/harmonized-field-data/se) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/se/se_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2019/thumbnail.webp" alt="Slovenia — 2019" width="120"> | [Slovenia — 2019](https://source.coop/ftw/benchmark-data/si/si_2019) | 4,300 | 4,300 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2020/thumbnail.webp" alt="Slovenia — 2020" width="120"> | [Slovenia — 2020](https://source.coop/ftw/benchmark-data/si/si_2020) | 4,282 | 4,282 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2021/thumbnail.webp" alt="Slovenia — 2021" width="120"> | [Slovenia — 2021](https://source.coop/ftw/benchmark-data/si/si_2021) | 4,286 | 4,286 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2022/thumbnail.webp" alt="Slovenia — 2022" width="120"> | [Slovenia — 2022](https://source.coop/ftw/benchmark-data/si/si_2022) | 4,286 | 4,286 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2023/thumbnail.webp" alt="Slovenia — 2023" width="120"> | [Slovenia — 2023](https://source.coop/ftw/benchmark-data/si/si_2023) | 4,287 | 4,287 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/si/si_2024/thumbnail.webp" alt="Slovenia — 2024" width="120"> | [Slovenia — 2024](https://source.coop/ftw/benchmark-data/si/si_2024) | 4,291 | 4,291 stored | [Public data, no use restrictions, cite the source (Javno dostopni podatki, ni omejitve uporabe, citiranje vira obvezno)](https://rkg.gov.si/vstop/) | [harmonized/si](https://source.coop/ftw/harmonized-field-data/si) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/si/si_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2018/thumbnail.webp" alt="Slovakia — 2018" width="120"> | [Slovakia — 2018](https://source.coop/ftw/benchmark-data/sk/sk_2018) | 9,856 | 9,856 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2018/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2019/thumbnail.webp" alt="Slovakia — 2019" width="120"> | [Slovakia — 2019](https://source.coop/ftw/benchmark-data/sk/sk_2019) | 9,906 | 9,906 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2019/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2020/thumbnail.webp" alt="Slovakia — 2020" width="120"> | [Slovakia — 2020](https://source.coop/ftw/benchmark-data/sk/sk_2020) | 9,935 | 9,935 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2021/thumbnail.webp" alt="Slovakia — 2021" width="120"> | [Slovakia — 2021](https://source.coop/ftw/benchmark-data/sk/sk_2021) | 9,925 | 9,925 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2022/thumbnail.webp" alt="Slovakia — 2022" width="120"> | [Slovakia — 2022](https://source.coop/ftw/benchmark-data/sk/sk_2022) | 9,916 | 9,916 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2023/thumbnail.webp" alt="Slovakia — 2023" width="120"> | [Slovakia — 2023](https://source.coop/ftw/benchmark-data/sk/sk_2023) | 9,621 | 9,621 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2024/thumbnail.webp" alt="Slovakia — 2024" width="120"> | [Slovakia — 2024](https://source.coop/ftw/benchmark-data/sk/sk_2024) | 10,036 | 10,036 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/sk/sk_2025/thumbnail.webp" alt="Slovakia — 2025" width="120"> | [Slovakia — 2025](https://source.coop/ftw/benchmark-data/sk/sk_2025) | 10,035 | 10,035 stored | [CC0-1.0](https://spdx.org/licenses/CC0-1.0.html) | [harmonized/sk](https://source.coop/ftw/harmonized-field-data/sk) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/sk/sk_2025/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020/thumbnail.webp" alt="Trazo with splits — 2020" width="120"> | [Trazo with splits — 2020](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020) | 3,688 | 3,688 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021/thumbnail.webp" alt="Trazo with splits — 2021" width="120"> | [Trazo with splits — 2021](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021) | 498 | 498 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022/thumbnail.webp" alt="Trazo with splits — 2022" width="120"> | [Trazo with splits — 2022](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022) | 590 | 590 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023/thumbnail.webp" alt="Trazo with splits — 2023" width="120"> | [Trazo with splits — 2023](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023) | 499 | 499 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024/thumbnail.webp" alt="Trazo with splits — 2024" width="120"> | [Trazo with splits — 2024](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024) | 1,371 | 1,371 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/wri_trazo_ml](https://source.coop/ftw/harmonized-field-data/wri_trazo_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024/collection.json) |
| <img src="https://data.source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017/thumbnail.webp" alt="South Africa (Fusion) — 2017" width="120"> | [South Africa (Fusion) — 2017](https://source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017) | 239 | 239 stored | [CC-BY-4.0](https://spdx.org/licenses/CC-BY-4.0.html) | [harmonized/za_fusion_ml](https://source.coop/ftw/harmonized-field-data/za_fusion_ml) | [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017/collection.json) |

### What each collection carries

| Collection | Label masks | Sentinel-2 imagery | HCAT crop labels |
| --- | --- | --- | --- |
| [Cambodia/Vietnam (AI4SF) — 2021](https://source.coop/ftw/benchmark-data/ai4sf_ml/ai4sf_ml_2021) | 797 | 797 stored | none |
| [Austria — 2018](https://source.coop/ftw/benchmark-data/at/at_2018) | 14,648 | 14,648 stored | 14,648 |
| [Austria — 2019](https://source.coop/ftw/benchmark-data/at/at_2019) | 14,646 | 14,646 stored | 14,646 |
| [Austria — 2020](https://source.coop/ftw/benchmark-data/at/at_2020) | 14,651 | 14,651 stored | 14,651 |
| [Austria — 2021](https://source.coop/ftw/benchmark-data/at/at_2021) | 14,661 | 14,661 stored | 14,661 |
| [Austria — 2022](https://source.coop/ftw/benchmark-data/at/at_2022) | 14,628 | 14,628 stored | 14,628 |
| [Austria — 2023](https://source.coop/ftw/benchmark-data/at/at_2023) | 14,639 | 14,639 stored | 14,639 |
| [Austria — 2024](https://source.coop/ftw/benchmark-data/at/at_2024) | 14,652 | 14,652 stored | 14,652 |
| [Austria — 2025](https://source.coop/ftw/benchmark-data/at/at_2025) | 14,671 | 14,671 stored | 14,671 |
| [Belgium, Flanders — 2018](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2018) | 2,939 | 2,939 stored | 2,939 |
| [Belgium, Flanders — 2019](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2019) | 2,945 | 2,945 stored | 2,945 |
| [Belgium, Flanders — 2020](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2020) | 2,941 | 2,941 stored | 2,941 |
| [Belgium, Flanders — 2021](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2021) | 2,943 | 2,943 stored | 2,943 |
| [Belgium, Flanders — 2022](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2022) | 2,946 | 2,946 stored | 2,946 |
| [Belgium, Flanders — 2023](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2023) | 2,948 | 2,948 stored | 2,948 |
| [Belgium, Flanders — 2024](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2024) | 2,949 | 2,949 stored | 2,949 |
| [Belgium, Flanders — 2025](https://source.coop/ftw/benchmark-data/be_vlg/be_vlg_2025) | 2,945 | 2,945 stored | 2,945 |
| [Belgium, Wallonia — 2022](https://source.coop/ftw/benchmark-data/be_wal/be_wal_2022) | 3,607 | 3,607 stored | 3,607 |
| [Bulgaria — 2021](https://source.coop/ftw/benchmark-data/bg/bg_2021) | 18,076 | 18,076 stored | none |
| [Bulgaria — 2022](https://source.coop/ftw/benchmark-data/bg/bg_2022) | 18,123 | 18,123 stored | none |
| [Bulgaria — 2023](https://source.coop/ftw/benchmark-data/bg/bg_2023) | 17,846 | 17,846 stored | none |
| [Bulgaria — 2024](https://source.coop/ftw/benchmark-data/bg/bg_2024) | 18,225 | 18,225 stored | none |
| [Bulgaria — 2025](https://source.coop/ftw/benchmark-data/bg/bg_2025) | 18,292 | 18,292 stored | none |
| [West Bahia, Brazil — 2020](https://source.coop/ftw/benchmark-data/br_ba_lem/br_ba_lem_2020) | 1,171 | 1,171 stored | none |
| [Switzerland, Aargau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ag_2025) | 346 | 346 stored | 346 |
| [Switzerland, Appenzell Innerrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ai_2025) | 14 | 14 stored | 14 |
| [Switzerland, Appenzell Ausserrhoden — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ar_2025) | 34 | 34 stored | 34 |
| [Switzerland, Bern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_be_2025) | 1,061 | 1,061 stored | 1,061 |
| [Switzerland, Basel-Landschaft — 2025](https://source.coop/ftw/benchmark-data/ch/ch_bl_2025) | 142 | 142 stored | 142 |
| [Switzerland, Fribourg — 2025](https://source.coop/ftw/benchmark-data/ch/ch_fr_2025) | 363 | 363 stored | 363 |
| [Switzerland, Geneva — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ge_2025) | 44 | 44 stored | 44 |
| [Switzerland, Jura — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ju_2025) | 179 | 179 stored | 179 |
| [Switzerland, Luzern — 2025](https://source.coop/ftw/benchmark-data/ch/ch_lu_2025) | 354 | 354 stored | 354 |
| [Switzerland, St. Gallen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sg_2025) | 339 | 339 stored | 339 |
| [Switzerland, Schaffhausen — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sh_2025) | 44 | 44 stored | 44 |
| [Switzerland, Solothurn — 2025](https://source.coop/ftw/benchmark-data/ch/ch_so_2025) | 193 | 193 stored | 193 |
| [Switzerland, Schwyz — 2025](https://source.coop/ftw/benchmark-data/ch/ch_sz_2025) | 139 | 139 stored | 139 |
| [Switzerland, Thurgau — 2025](https://source.coop/ftw/benchmark-data/ch/ch_tg_2025) | 187 | 187 stored | 187 |
| [Switzerland, Uri — 2025](https://source.coop/ftw/benchmark-data/ch/ch_ur_2025) | 15 | 15 stored | 15 |
| [Switzerland, Valais — 2025](https://source.coop/ftw/benchmark-data/ch/ch_vs_2025) | 145 | 145 stored | 145 |
| [Switzerland, Zug — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zg_2025) | 32 | 32 stored | 32 |
| [Switzerland, Zürich — 2025](https://source.coop/ftw/benchmark-data/ch/ch_zh_2025) | 423 | 423 stored | 423 |
| [Czechia — 2019](https://source.coop/ftw/benchmark-data/cz/cz_2019) | 14,444 | 14,444 stored | 14,444 |
| [Czechia — 2020](https://source.coop/ftw/benchmark-data/cz/cz_2020) | 14,576 | 14,576 stored | 14,576 |
| [Czechia — 2021](https://source.coop/ftw/benchmark-data/cz/cz_2021) | 14,572 | 14,572 stored | 14,572 |
| [Czechia — 2022](https://source.coop/ftw/benchmark-data/cz/cz_2022) | 14,604 | 14,604 stored | 14,604 |
| [Czechia — 2023](https://source.coop/ftw/benchmark-data/cz/cz_2023) | 15,060 | 15,060 stored | 15,060 |
| [Czechia — 2024](https://source.coop/ftw/benchmark-data/cz/cz_2024) | 15,064 | 15,064 stored | 15,064 |
| [Czechia — 2025](https://source.coop/ftw/benchmark-data/cz/cz_2025) | 14,836 | 14,836 stored | 14,836 |
| [Germany, Lower Saxony/Bremen/Hamburg — 2025](https://source.coop/ftw/benchmark-data/de_nds/de_nds_2025) | 10,891 | 10,891 stored | 10,891 |
| [Germany, Schleswig-Holstein — 2023](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2023) | 3,452 | 3,452 stored | none |
| [Germany, Schleswig-Holstein — 2024](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2024) | 3,451 | 3,451 stored | none |
| [Germany, Schleswig-Holstein — 2025](https://source.coop/ftw/benchmark-data/de_sh/de_sh_2025) | 3,451 | 3,451 stored | none |
| [Denmark — 2017](https://source.coop/ftw/benchmark-data/dk/dk_2017) | 9,762 | 9,762 stored | 9,762 |
| [Denmark — 2018](https://source.coop/ftw/benchmark-data/dk/dk_2018) | 9,735 | 9,735 stored | 9,735 |
| [Denmark — 2019](https://source.coop/ftw/benchmark-data/dk/dk_2019) | 9,731 | 9,731 stored | 9,731 |
| [Denmark — 2020](https://source.coop/ftw/benchmark-data/dk/dk_2020) | 9,727 | 9,727 stored | 9,727 |
| [Denmark — 2021](https://source.coop/ftw/benchmark-data/dk/dk_2021) | 9,721 | 9,721 stored | 9,721 |
| [Denmark — 2022](https://source.coop/ftw/benchmark-data/dk/dk_2022) | 9,712 | 9,712 stored | 9,712 |
| [Denmark — 2023](https://source.coop/ftw/benchmark-data/dk/dk_2023) | 9,703 | 9,703 stored | 9,703 |
| [Denmark — 2024](https://source.coop/ftw/benchmark-data/dk/dk_2024) | 9,745 | 9,745 stored | 9,745 |
| [Denmark — 2025](https://source.coop/ftw/benchmark-data/dk/dk_2025) | 9,713 | 9,713 stored | 9,713 |
| [Lithuania (EuroCrops) — 2021](https://source.coop/ftw/benchmark-data/ec_lt/ec_lt_2021) | 13,610 | 13,610 stored | 13,610 |
| [Estonia — 2017](https://source.coop/ftw/benchmark-data/ee/ee_2017) | 7,745 | 7,745 stored | 7,745 |
| [Estonia — 2018](https://source.coop/ftw/benchmark-data/ee/ee_2018) | 7,765 | 7,765 stored | 7,765 |
| [Estonia — 2019](https://source.coop/ftw/benchmark-data/ee/ee_2019) | 7,787 | 7,787 stored | 7,787 |
| [Estonia — 2020](https://source.coop/ftw/benchmark-data/ee/ee_2020) | 7,807 | 7,807 stored | 7,807 |
| [Estonia — 2021](https://source.coop/ftw/benchmark-data/ee/ee_2021) | 7,853 | 7,853 stored | 7,853 |
| [Estonia — 2022](https://source.coop/ftw/benchmark-data/ee/ee_2022) | 7,871 | 7,871 stored | 7,871 |
| [Estonia — 2023](https://source.coop/ftw/benchmark-data/ee/ee_2023) | 7,606 | 7,606 stored | 7,606 |
| [Estonia — 2024](https://source.coop/ftw/benchmark-data/ee/ee_2024) | 7,562 | 7,562 stored | 7,562 |
| [Spain, wall to wall — 2025](https://source.coop/ftw/benchmark-data/es/es_2025) | 53,389 | 53,389 stored | 53,283 |
| [Spain, presence only — 2025](https://source.coop/ftw/benchmark-data/es/es_po_2025) | 29,795 | 29,795 stored | 29,795 |
| [Spain, Catalonia — 2024](https://source.coop/ftw/benchmark-data/es_cat/es_cat_2024) | 5,814 | 5,814 stored | 5,814 |
| [Spain, Castilla-La Mancha — 2024](https://source.coop/ftw/benchmark-data/es_cm/es_cm_2024) | 18,003 | 18,003 stored | 18,003 |
| [Spain, Balearic Islands — 2024](https://source.coop/ftw/benchmark-data/es_ib/es_ib_2024) | 855 | 855 stored | none |
| [Spain, Valencian Community — 2024](https://source.coop/ftw/benchmark-data/es_vc/es_vc_2024) | 4,964 | 4,964 stored | 4,964 |
| [Finland — 2020](https://source.coop/ftw/benchmark-data/fi/fi_2020) | 37,465 | 37,465 stored | 37,465 |
| [Finland — 2021](https://source.coop/ftw/benchmark-data/fi/fi_2021) | 37,162 | 37,162 stored | 37,162 |
| [Finland — 2022](https://source.coop/ftw/benchmark-data/fi/fi_2022) | 37,146 | 37,146 stored | 37,146 |
| [Finland — 2023](https://source.coop/ftw/benchmark-data/fi/fi_2023) | 36,695 | 36,695 stored | 36,695 |
| [Finland — 2024](https://source.coop/ftw/benchmark-data/fi/fi_2024) | 36,004 | 36,004 stored | 36,004 |
| [Finland — 2025](https://source.coop/ftw/benchmark-data/fi/fi_2025) | 35,612 | 35,612 stored | 35,612 |
| [France — 2017](https://source.coop/ftw/benchmark-data/fr/fr_2017) | 122,327 | 122,327 stored | 122,327 |
| [France — 2018](https://source.coop/ftw/benchmark-data/fr/fr_2018) | 122,276 | 122,276 stored | 122,276 |
| [France — 2019](https://source.coop/ftw/benchmark-data/fr/fr_2019) | 122,369 | 122,369 stored | 122,369 |
| [France — 2020](https://source.coop/ftw/benchmark-data/fr/fr_2020) | 122,390 | 122,390 stored | 122,390 |
| [France — 2021](https://source.coop/ftw/benchmark-data/fr/fr_2021) | 122,467 | 122,467 stored | 122,467 |
| [France — 2022](https://source.coop/ftw/benchmark-data/fr/fr_2022) | 122,430 | 122,430 stored | 122,430 |
| [France — 2023](https://source.coop/ftw/benchmark-data/fr/fr_2023) | 122,313 | 122,313 stored | 122,276 |
| [France — 2024](https://source.coop/ftw/benchmark-data/fr/fr_2024) | 122,309 | 122,309 stored | 122,277 |
| [GloCAB — 2017](https://source.coop/ftw/benchmark-data/glocab/glocab_2017) | 6,067 | 6,067 stored | none |
| [GloCAB — 2018](https://source.coop/ftw/benchmark-data/glocab/glocab_2018) | 598 | 598 stored | none |
| [GloCAB — 2019](https://source.coop/ftw/benchmark-data/glocab/glocab_2019) | 5,010 | 5,010 stored | none |
| [GloCAB — 2020](https://source.coop/ftw/benchmark-data/glocab/glocab_2020) | 12,559 | 12,559 stored | none |
| [Croatia — 2017](https://source.coop/ftw/benchmark-data/hr/hr_2017) | 9,676 | 9,676 stored | 9,676 |
| [Croatia — 2018](https://source.coop/ftw/benchmark-data/hr/hr_2018) | 9,704 | 9,704 stored | 9,704 |
| [Croatia — 2019](https://source.coop/ftw/benchmark-data/hr/hr_2019) | 9,724 | 9,724 stored | 9,724 |
| [Croatia — 2020](https://source.coop/ftw/benchmark-data/hr/hr_2020) | 9,703 | 9,703 stored | 9,703 |
| [Croatia — 2021](https://source.coop/ftw/benchmark-data/hr/hr_2021) | 9,734 | 9,734 stored | 9,734 |
| [Croatia — 2022](https://source.coop/ftw/benchmark-data/hr/hr_2022) | 9,715 | 9,715 stored | 9,715 |
| [Croatia — 2023](https://source.coop/ftw/benchmark-data/hr/hr_2023) | 9,680 | 9,680 stored | 9,680 |
| [Croatia — 2024](https://source.coop/ftw/benchmark-data/hr/hr_2024) | 9,646 | 9,646 stored | 9,646 |
| [Ireland — 2022](https://source.coop/ftw/benchmark-data/ie/ie_2022) | 16,734 | 16,734 stored | 16,734 |
| [Ireland — 2023](https://source.coop/ftw/benchmark-data/ie/ie_2023) | 16,762 | 16,762 stored | 16,762 |
| [Ireland — 2024](https://source.coop/ftw/benchmark-data/ie/ie_2024) | 16,757 | 16,757 stored | 16,757 |
| [India 10k — 2020](https://source.coop/ftw/benchmark-data/in_10k_ml/in_10k_ml_2020) | 2,411 | 2,411 stored | none |
| [Italy, Tuscany — 2018](https://source.coop/ftw/benchmark-data/it_1/it_1_2018) | 4,515 | 4,515 stored | 4,515 |
| [Italy, Tuscany — 2019](https://source.coop/ftw/benchmark-data/it_1/it_1_2019) | 4,713 | 4,713 stored | 4,713 |
| [Italy, Tuscany — 2020](https://source.coop/ftw/benchmark-data/it_1/it_1_2020) | 4,673 | 4,673 stored | 4,673 |
| [Italy, Tuscany — 2022](https://source.coop/ftw/benchmark-data/it_1/it_1_2022) | 4,679 | 4,679 stored | 4,679 |
| [Japan — 2021](https://source.coop/ftw/benchmark-data/jp/jp_2021) | 61,118 | 61,118 stored | none |
| [Japan — 2022](https://source.coop/ftw/benchmark-data/jp/jp_2022) | 61,063 | 61,063 stored | none |
| [Japan — 2023](https://source.coop/ftw/benchmark-data/jp/jp_2023) | 61,059 | 61,059 stored | none |
| [Japan — 2024](https://source.coop/ftw/benchmark-data/jp/jp_2024) | 61,045 | 61,045 stored | none |
| [Mapping Africa — 2017](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2017) | 6,968 | 6,968 stored | none |
| [Mapping Africa — 2018](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2018) | 7,224 | 7,224 stored | none |
| [Mapping Africa — 2019](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2019) | 7,361 | 7,361 stored | none |
| [Mapping Africa — 2020](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2020) | 7,768 | 7,768 stored | none |
| [Mapping Africa — 2021](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2021) | 7,141 | 7,141 stored | none |
| [Mapping Africa — 2022](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2022) | 7,263 | 7,263 stored | none |
| [Mapping Africa — 2023](https://source.coop/ftw/benchmark-data/lacuna/lacuna_2023) | 6,971 | 6,971 stored | none |
| [Lithuania — 2024](https://source.coop/ftw/benchmark-data/lt/lt_2024) | 14,270 | 14,270 stored | 14,270 |
| [Lithuania — 2025](https://source.coop/ftw/benchmark-data/lt/lt_2025) | 14,287 | 14,287 stored | 14,287 |
| [Latvia — 2017](https://source.coop/ftw/benchmark-data/lv/lv_2017) | 13,070 | 13,070 stored | 13,070 |
| [Latvia — 2018](https://source.coop/ftw/benchmark-data/lv/lv_2018) | 13,081 | 13,081 stored | 13,081 |
| [Latvia — 2019](https://source.coop/ftw/benchmark-data/lv/lv_2019) | 13,128 | 13,128 stored | 13,128 |
| [Latvia — 2020](https://source.coop/ftw/benchmark-data/lv/lv_2020) | 13,142 | 13,142 stored | 13,142 |
| [Latvia — 2021](https://source.coop/ftw/benchmark-data/lv/lv_2021) | 13,127 | 13,127 stored | 13,127 |
| [Latvia — 2022](https://source.coop/ftw/benchmark-data/lv/lv_2022) | 13,120 | 13,120 stored | 13,120 |
| [Latvia — 2023](https://source.coop/ftw/benchmark-data/lv/lv_2023) | 13,082 | 13,082 stored | 13,082 |
| [Latvia — 2024](https://source.coop/ftw/benchmark-data/lv/lv_2024) | 13,110 | 13,110 stored | 13,110 |
| [Latvia — 2025](https://source.coop/ftw/benchmark-data/lv/lv_2025) | 13,114 | 13,114 stored | 13,114 |
| [Netherlands (Crops) — 2017](https://source.coop/ftw/benchmark-data/nl/nl_2017) | 7,600 | 7,600 stored | 7,600 |
| [Netherlands (Crops) — 2018](https://source.coop/ftw/benchmark-data/nl/nl_2018) | 7,594 | 7,594 stored | 7,594 |
| [Netherlands (Crops) — 2019](https://source.coop/ftw/benchmark-data/nl/nl_2019) | 7,582 | 7,582 stored | 7,582 |
| [Netherlands (Crops) — 2020](https://source.coop/ftw/benchmark-data/nl/nl_2020) | 7,592 | 7,592 stored | 7,592 |
| [Netherlands (Crops) — 2021](https://source.coop/ftw/benchmark-data/nl/nl_2021) | 7,596 | 7,596 stored | 7,596 |
| [Netherlands (Crops) — 2022](https://source.coop/ftw/benchmark-data/nl/nl_2022) | 7,590 | 7,590 stored | 7,590 |
| [Netherlands (Crops) — 2023](https://source.coop/ftw/benchmark-data/nl/nl_2023) | 7,610 | 7,610 stored | 7,610 |
| [Netherlands (Crops) — 2024](https://source.coop/ftw/benchmark-data/nl/nl_2024) | 7,583 | 7,583 stored | 7,583 |
| [Netherlands (Crops) — 2025](https://source.coop/ftw/benchmark-data/nl/nl_2025) | 7,574 | 7,574 stored | 7,574 |
| [Portugal — 2017](https://source.coop/ftw/benchmark-data/pt/pt_2017) | 20,100 | 20,100 stored | 20,100 |
| [Portugal — 2018](https://source.coop/ftw/benchmark-data/pt/pt_2018) | 20,159 | 20,159 stored | 20,159 |
| [Portugal — 2019](https://source.coop/ftw/benchmark-data/pt/pt_2019) | 20,402 | 20,402 stored | 20,402 |
| [Portugal — 2020](https://source.coop/ftw/benchmark-data/pt/pt_2020) | 20,105 | 20,105 stored | 20,105 |
| [Portugal — 2021](https://source.coop/ftw/benchmark-data/pt/pt_2021) | 20,401 | 20,401 stored | 20,401 |
| [Portugal — 2022](https://source.coop/ftw/benchmark-data/pt/pt_2022) | 20,435 | 20,435 stored | 20,435 |
| [Portugal — 2023](https://source.coop/ftw/benchmark-data/pt/pt_2023) | 20,075 | 20,075 stored | 20,075 |
| [Portugal — 2025](https://source.coop/ftw/benchmark-data/pt/pt_2025) | 20,373 | 20,373 stored | 20,373 |
| [Rwanda — 2021](https://source.coop/ftw/benchmark-data/rw_rwanda_ml/rw_rwanda_ml_2021) | 72 | 72 stored | none |
| [Sweden — 2017](https://source.coop/ftw/benchmark-data/se/se_2017) | 33,018 | 33,018 stored | 33,018 |
| [Sweden — 2018](https://source.coop/ftw/benchmark-data/se/se_2018) | 32,709 | 32,709 stored | 32,709 |
| [Sweden — 2019](https://source.coop/ftw/benchmark-data/se/se_2019) | 32,961 | 32,961 stored | 32,961 |
| [Sweden — 2020](https://source.coop/ftw/benchmark-data/se/se_2020) | 32,852 | 32,852 stored | 32,852 |
| [Sweden — 2021](https://source.coop/ftw/benchmark-data/se/se_2021) | 32,907 | 32,907 stored | 32,907 |
| [Sweden — 2022](https://source.coop/ftw/benchmark-data/se/se_2022) | 32,829 | 32,829 stored | 32,829 |
| [Sweden — 2023](https://source.coop/ftw/benchmark-data/se/se_2023) | 32,722 | 32,722 stored | 32,722 |
| [Sweden — 2024](https://source.coop/ftw/benchmark-data/se/se_2024) | 32,496 | 32,496 stored | 32,496 |
| [Sweden — 2025](https://source.coop/ftw/benchmark-data/se/se_2025) | 32,634 | 32,634 stored | 32,634 |
| [Slovenia — 2019](https://source.coop/ftw/benchmark-data/si/si_2019) | 4,300 | 4,300 stored | 4,300 |
| [Slovenia — 2020](https://source.coop/ftw/benchmark-data/si/si_2020) | 4,282 | 4,282 stored | 4,282 |
| [Slovenia — 2021](https://source.coop/ftw/benchmark-data/si/si_2021) | 4,286 | 4,286 stored | 4,286 |
| [Slovenia — 2022](https://source.coop/ftw/benchmark-data/si/si_2022) | 4,286 | 4,286 stored | 4,286 |
| [Slovenia — 2023](https://source.coop/ftw/benchmark-data/si/si_2023) | 4,287 | 4,287 stored | 4,287 |
| [Slovenia — 2024](https://source.coop/ftw/benchmark-data/si/si_2024) | 4,291 | 4,291 stored | 4,291 |
| [Slovakia — 2018](https://source.coop/ftw/benchmark-data/sk/sk_2018) | 9,856 | 9,856 stored | 9,856 |
| [Slovakia — 2019](https://source.coop/ftw/benchmark-data/sk/sk_2019) | 9,906 | 9,906 stored | 9,906 |
| [Slovakia — 2020](https://source.coop/ftw/benchmark-data/sk/sk_2020) | 9,935 | 9,935 stored | 9,935 |
| [Slovakia — 2021](https://source.coop/ftw/benchmark-data/sk/sk_2021) | 9,925 | 9,925 stored | 9,925 |
| [Slovakia — 2022](https://source.coop/ftw/benchmark-data/sk/sk_2022) | 9,916 | 9,916 stored | 9,916 |
| [Slovakia — 2023](https://source.coop/ftw/benchmark-data/sk/sk_2023) | 9,621 | 9,621 stored | 9,621 |
| [Slovakia — 2024](https://source.coop/ftw/benchmark-data/sk/sk_2024) | 10,036 | 10,036 stored | 10,036 |
| [Slovakia — 2025](https://source.coop/ftw/benchmark-data/sk/sk_2025) | 10,035 | 10,035 stored | 10,035 |
| [Trazo with splits — 2020](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2020) | 3,688 | 3,688 stored | none |
| [Trazo with splits — 2021](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2021) | 498 | 498 stored | none |
| [Trazo with splits — 2022](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2022) | 590 | 590 stored | none |
| [Trazo with splits — 2023](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2023) | 499 | 499 stored | none |
| [Trazo with splits — 2024](https://source.coop/ftw/benchmark-data/wri_trazo_ml/wri_trazo_ml_2024) | 1,371 | 1,371 stored | none |
| [South Africa (Fusion) — 2017](https://source.coop/ftw/benchmark-data/za_fusion_ml/za_fusion_ml_2017) | 239 | 239 stored | 239 |

`stored` means four-band GeoTIFFs (red, green, blue, NIR at 10 m) clipped to the chip's mask footprint and published with it: the Q1-Q4 Sentinel-2 quarterly cloudless mosaics of the collection's year (and planting/harvest scenes, where a collection has them). `linked` means the chip's imagery items point at whole Sentinel-2 scenes on the source STAC API, for a reader to window. A chip with no imagery still carries its masks (and its row in the all-chips table) — pair it with imagery of your own, on the footprint in `items.parquet`.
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

Each row also has the chip's `dataset`, `group` (its source folder), `id`, `block`
(its 3x3 block of grid cells), `unit_admin2_v1`, its
`admin0_iso3`, `admin0_name`, `admin1_name` and `admin2_name`, and the collection's
`license`, `license_url` and `license_category`
(`public-domain`, `attribution` and `share-alike` allow any use, including commercial;
then `non-commercial`, `restricted`, and `unknown` where the terms aren't clear yet),
and `presence_only`.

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
