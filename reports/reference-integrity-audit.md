# Reference Integrity Audit

This audit checks citation-key consistency, type-specific bibliography metadata, persistent article identifiers, public-source access notes, and placeholder text. Advisory rows record missing persistent identifiers that can still be improved without blocking the package.

## Summary

- Ready rows: `71`.
- Advisory rows: `0`.
- Blocked rows: `0`.

| Audit | Subject | Status | Detail |
| --- | --- | --- | --- |
| citation-key-summary | all-citations | ready | citedKeys=37; bibliographyEntries=37; missing=0; unused=0 |
| entry-required-fields | baumgartnerJones2009 | ready | type=book; cited=yes |
| entry-persistent-id | bertrand2014whom | ready | doi=yes |
| entry-required-fields | bertrand2014whom | ready | type=article; cited=yes |
| entry-persistent-id | blanes2012 | ready | doi=yes |
| entry-required-fields | blanes2012 | ready | type=article; cited=yes |
| entry-required-fields | carpenterMoss2014 | ready | type=book; cited=yes |
| entry-persistent-id | dalbo2006capture | ready | doi=yes |
| entry-required-fields | dalbo2006capture | ready | type=article; cited=yes |
| entry-persistent-id | deFigueiredoRichter2014 | ready | doi=yes |
| entry-required-fields | deFigueiredoRichter2014 | ready | type=article; cited=yes |
| entry-persistent-id | dodd2019 | ready | doi=yes |
| entry-required-fields | dodd2019 | ready | type=article; cited=yes |
| entry-required-fields | epaRIA2024 | ready | type=misc; cited=yes |
| entry-required-fields | epaResponse2024 | ready | type=misc; cited=yes |
| entry-required-fields | fan2026 | ready | type=inproceedings; cited=yes |
| entry-required-fields | fecData | ready | type=misc; cited=yes |
| entry-required-fields | federalRegisterApi | ready | type=misc; cited=yes |
| entry-persistent-id | fremeth2018 | ready | doi=yes |
| entry-required-fields | fremeth2018 | ready | type=article; cited=yes |
| entry-persistent-id | furnas2025 | ready | doi=yes |
| entry-required-fields | furnas2025 | ready | type=article; cited=yes |
| entry-persistent-id | grimm2010odd | ready | doi=yes |
| entry-required-fields | grimm2010odd | ready | type=article; cited=yes |
| entry-persistent-id | hallDeardorff2006 | ready | doi=yes |
| entry-required-fields | hallDeardorff2006 | ready | type=article; cited=yes |
| entry-required-fields | irsEoBmf | ready | type=misc; cited=yes |
| entry-persistent-id | kallaBroockman2016 | ready | doi=yes |
| entry-required-fields | kallaBroockman2016 | ready | type=article; cited=yes |
| entry-persistent-id | kim2026 | ready | doi=yes |
| entry-required-fields | kim2026 | ready | type=article; cited=yes |
| entry-required-fields | ldaData | ready | type=misc; cited=yes |
| entry-persistent-id | love2026 | ready | doi=yes |
| entry-required-fields | love2026 | ready | type=article; cited=yes |
| entry-required-fields | mema2023 | ready | type=misc; cited=yes |
| entry-persistent-id | morris2019 | ready | doi=yes |
| entry-required-fields | morris2019 | ready | type=article; cited=yes |
| entry-persistent-id | naughton2009commenter | ready | doi=yes |
| entry-required-fields | naughton2009commenter | ready | type=article; cited=yes |
| entry-required-fields | nycCfbData | ready | type=misc; cited=yes |
| entry-persistent-id | pakull2020 | ready | doi=yes |
| entry-required-fields | pakull2020 | ready | type=article; cited=yes |
| entry-persistent-id | pralle2003venue | ready | doi=yes |
| entry-required-fields | pralle2003venue | ready | type=article; cited=yes |
| entry-required-fields | proposal2023 | ready | type=misc; cited=yes |
| entry-required-fields | regulationsGovApi | ready | type=misc; cited=yes |
| entry-required-fields | samAwards | ready | type=misc; cited=yes |
| entry-persistent-id | science | ready | doi=yes |
| entry-required-fields | science | ready | type=article; cited=yes |
| entry-required-fields | seattleVouchers | ready | type=misc; cited=yes |
| entry-required-fields | shadow2023 | ready | type=misc; cited=yes |
| entry-required-fields | shadow2026 | ready | type=misc; cited=yes |
| entry-required-fields | usaspending | ready | type=misc; cited=yes |
| entry-persistent-id | windrum2007empirical | ready | doi=no; stableUrl=yes |
| entry-required-fields | windrum2007empirical | ready | type=article; cited=yes |
| entry-persistent-id | yackeeYackee2006 | ready | doi=yes |
| entry-required-fields | yackeeYackee2006 | ready | type=article; cited=yes |
| placeholder-summary | references.bib | ready | placeholderHits=0 |
| source-metadata | epaRIA2024 | ready | accessedNote=yes; url=yes |
| source-metadata | epaResponse2024 | ready | accessedNote=yes; url=yes |
| source-metadata | fecData | ready | accessedNote=yes; url=yes |
| source-metadata | federalRegisterApi | ready | accessedNote=yes; url=yes |
| source-metadata | irsEoBmf | ready | accessedNote=yes; url=yes |
| source-metadata | ldaData | ready | accessedNote=yes; url=yes |
| source-metadata | mema2023 | ready | accessedNote=yes; url=yes |
| source-metadata | nycCfbData | ready | accessedNote=yes; url=yes |
| source-metadata | proposal2023 | ready | accessedNote=yes; url=yes |
| source-metadata | regulationsGovApi | ready | accessedNote=yes; url=yes |
| source-metadata | samAwards | ready | accessedNote=yes; url=yes |
| source-metadata | seattleVouchers | ready | accessedNote=yes; url=yes |
| source-metadata | usaspending | ready | accessedNote=yes; url=yes |

## Boundary

`blocked` rows indicate missing cited keys, missing required fields, placeholder text, or missing public-source access metadata. `advisory` rows identify nonblocking metadata gaps such as article entries with neither a DOI nor a stable URL, or uncited bibliography entries.
