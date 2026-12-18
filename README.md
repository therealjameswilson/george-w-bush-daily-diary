# George W. Bush Daily Diary

[Browse the diary](https://therealjameswilson.github.io/george-w-bush-daily-diary/) · [Closed-system ZIP](https://github.com/therealjameswilson/george-w-bush-daily-diary/releases/download/v1.0/George-W-Bush-Daily-Diary-Closed-System.zip) · [Smaller offline reader](https://github.com/therealjameswilson/george-w-bush-daily-diary/releases/download/v1.0/George-W-Bush-Daily-Diary.zip) · [Source notes CSV](provenance.csv)

Search the [Presidential Daily Diary series](https://catalog.archives.gov/id/6921688) in the George W. Bush Presidential Library’s Records of the Office of Appointments and Scheduling (GWB-SCH). The calendar spans January 20, 2001 through January 20, 2009. The [Bush Library guide](https://www.georgewbushlibrary.gov/research/topic-guides/presidential-daily-diary) describes the series.

| Material | Dates |
| --- | ---: |
| Released diary entries | 589 |
| Withdrawal material only | 17 |
| No digitized folder in this series | 2,317 |

The [September 11, 2001 entry](https://therealjameswilson.github.io/george-w-bush-daily-diary/#2001-09-11?q=Cheney) opens on the first of 13 matches for Cheney. Use the arrows beside the count to move through the document. OCR can miss names or misplace highlights. Consult the original scans before quoting.

## Editorial practice

Copy reproduces the FRUS-style source note on the PDF’s last page. The note identifies the repository, presidential records, office, series, release box, folder and day. Check the separate release number, catalog identifier, original page range and editorial notes. The format follows previous FRUS projects. It is an independent editorial aid.

The 513 folder PDFs include 28 multi-day files. The project preserves appendices and day-specific markers with the entries. Some reading copies use high-contrast conversion at the scan's original resolution. Folder-level administrative sheets and full tonal detail remain available in the unmodified originals.

The [April 3, 2003 catalog description](https://catalog.archives.gov/id/36601594) and [adjacent record](https://catalog.archives.gov/id/36601592) appear to have exchanged file links. The reader uses the dated daily diary from the latter, consistent with the [Library finding aid](https://www.georgewbushlibrary.gov/research/finding-aids/foia-requests/2014-0157-f-records-skull-and-bones-society). The unrelated subject file is excluded. Three additional descriptions without scans point to dates covered by other digitized folders. See the [format guide](reconstruction/FORMAT.txt) for details.

## Offline use

Extract the entire release ZIP and open **index.html**. The [complete edition](https://github.com/therealjameswilson/george-w-bush-daily-diary/releases/tag/v1.0) includes all 513 original PDFs, a no-script index, the file checker, [instructions](reconstruction/START-HERE.txt) and an [optional prompt for local ChatGPT 5.4](reconstruction/CHATGPT-5.4.txt). Reading requires no installation, network access, server or AI. The smaller edition contains the same 606 dated PDFs, highlights and CSV. Its folder links require a connection.

Preserve the complete ZIP or keep originals/, recovery/ and SHA256SUMS.txt. From the extracted kit, Python 3.8+ can verify and rebuild the archive without external libraries. Choose a new destination.

~~~sh
python3 recovery/reconstruct.py verify
python3 recovery/reconstruct.py rebuild ../Bush-Diary-Restored
~~~

The GitHub source checkout serves the public site. To package it again with the originals from the full release, run the following from the checkout with a new output directory.

~~~sh
python3 reconstruction/prepare.py ../originals ../George-W-Bush-Daily-Diary-Closed-System
~~~

The viewer uses [PDF.js](https://mozilla.github.io/pdf.js/) under the [Apache License 2.0](pdfjs-license.txt). The cover is an AI illustration. This independent project is unaffiliated with NARA and the Department of State. Review the catalog for applicable use restrictions.
