# Project filename allocation

New scene and reference-note paths use ASCII letters/digits and single hyphens.
Ukrainian letters use the [Cabinet of Ministers transliteration table](https://dpss.gov.ua/storage/app/sites/12/uploaded-files/sertifikati-na-eksport-z-ukrayini/table-transliteration.pdf#page=1)
as the letter-mapping basis. The application additionally applies NFC and
case folding, converts word separators to hyphens, and strips leading/trailing
hyphens. A Ukrainian apostrophe between Ukrainian letters and the soft sign
do not create a new word. The digraph зг maps to zgh; г and ґ map to h and g.
Є/ї/й/ю/я use the table's word-initial and other-position forms. Unsupported
scripts are not transliterated; non-ASCII residues act as separators. Empty
slugs fall back to `untitled`; an actual blank title remains invalid.

The basename uses at most 240 ASCII bytes, including `.txt` and a numeric
collision suffix. Windows device basenames are prefixed with `file-`.
Manual and batch allocators skip existing manifest paths, reserved batch paths
and occupied files, and existing exclusive-create/rollback checks still apply.

Display titles, scene IDs, saved paths and references are unchanged when a
project is reopened or saved. The new rule allocates new file paths for items
created manually, imported, duplicated or proposed during setup/Auto-pilot.
A deliberate rename with file-rename enabled can allocate a new filename.
There is no automatic migration.
